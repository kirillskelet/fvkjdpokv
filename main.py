import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

class GitHubUserFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
      
        self.favorites_file = "favorites.json"
        self.favorites = self.load_favorites()
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Поле поиска
        ttk.Label(main_frame, text="Поиск пользователя GitHub:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.search_entry = ttk.Entry(main_frame, width=50)
        self.search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        
        self.search_button = ttk.Button(main_frame, text="Найти", command=self.search_user)
        self.search_button.grid(row=0, column=2, pady=5, padx=5)
        
        # Привязка Enter к поиску
        self.search_entry.bind('<Return>', lambda event: self.search_user())
        
        # Разделитель
        ttk.Separator(main_frame, orient='horizontal').grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Результаты поиска
        ttk.Label(main_frame, text="Результаты поиска:").grid(row=2, column=0, sticky=tk.W, pady=5)
        
        # Создаём фрейм с прокруткой для результатов
        results_frame = ttk.Frame(main_frame)
        results_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        scrollbar = ttk.Scrollbar(results_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.results_listbox = tk.Listbox(results_frame, height=10, yscrollcommand=scrollbar.set)
        self.results_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.results_listbox.yview)
        
        # Привязка выбора элемента
        self.results_listbox.bind('<<ListboxSelect>>', self.on_user_select)
        
        # Кнопки управления
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=10)
        
        self.add_favorite_btn = ttk.Button(button_frame, text="★ Добавить в избранное", command=self.add_to_favorites)
        self.add_favorite_btn.pack(side=tk.LEFT, padx=5)
        
        self.view_favorites_btn = ttk.Button(button_frame, text="Показать избранное", command=self.show_favorites)
        self.view_favorites_btn.pack(side=tk.LEFT, padx=5)
        
        # Разделитель
        ttk.Separator(main_frame, orient='horizontal').grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Детали пользователя
        ttk.Label(main_frame, text="Детали пользователя:").grid(row=6, column=0, sticky=tk.W, pady=5)
        
        self.user_details_text = tk.Text(main_frame, height=12, wrap=tk.WORD)
        self.user_details_text.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
    def search_user(self):
        """Поиск пользователя на GitHub"""
        username = self.search_entry.get().strip()
        
        # Проверка корректности ввода
        if not username:
            messagebox.showwarning("Предупреждение", "Поле поиска не может быть пустым!")
            return
        
        try:
            # Запрос к GitHub API
            url = f"https://api.github.com/users/{username}"
            response = requests.get(url, headers={
                'Accept': 'application/vnd.github.v3+json'
            })
            
            if response.status_code == 200:
                user_data = response.json()
                self.display_user_details(user_data)
                self.update_results_list([user_data])
            elif response.status_code == 404:
                messagebox.showinfo("Не найдено", f"Пользователь '{username}' не найден на GitHub.")
                self.user_details_text.delete(1.0, tk.END)
                self.user_details_text.insert(tk.END, "Пользователь не найден.")
                self.results_listbox.delete(0, tk.END)
            else:
                messagebox.showerror("Ошибка", f"Ошибка API: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка соединения", f"Не удалось подключиться к GitHub API.\n{str(e)}")
    
    def update_results_list(self, users):
        """Обновление списка результатов"""
        self.results_listbox.delete(0, tk.END)
        for user in users:
            self.results_listbox.insert(tk.END, f"@{user['login']}")
    
    def on_user_select(self, event):
        """Обработка выбора пользователя из списка"""
        selection = self.results_listbox.curselection()
        if selection:
            username = self.results_listbox.get(selection[0]).lstrip('@')
            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, username)
            self.search_user()
    
    def display_user_details(self, user):
        """Отображение детальной информации о пользователе"""
        details = f"""
📌 Имя: {user.get('name', 'Не указано')}
🔹 Логин: {user['login']}
📅 Дата регистрации: {user.get('created_at', 'Не указано')[:10]}
📍 Локация: {user.get('location', 'Не указана')}
🌐 Блог: {user.get('blog', 'Не указан')}
📊 Репозитории: {user.get('public_repos', 0)}
👥 Подписчики: {user.get('followers', 0)}
👤 Подписки: {user.get('following', 0)}
💼 Компания: {user.get('company', 'Не указана')}
🔗 Профиль: {user['html_url']}
        """
        self.user_details_text.delete(1.0, tk.END)
        self.user_details_text.insert(tk.END, details.strip())
        
        # Сохраняем текущего пользователя для добавления в избранное
        self.current_user = user
    
    def load_favorites(self):
        """Загрузка избранных пользователей из JSON файла"""
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def save_favorites(self):
        """Сохранение избранных пользователей в JSON файл"""
        with open(self.favorites_file, 'w', encoding='utf-8') as f:
            json.dump(self.favorites, f, ensure_ascii=False, indent=2)
    
    def add_to_favorites(self):
        """Добавление текущего пользователя в избранное"""
        if hasattr(self, 'current_user') and self.current_user:
            username = self.current_user['login']
            if username not in self.favorites:
                self.favorites[username] = {
                    'login': username,
                    'name': self.current_user.get('name', ''),
                    'html_url': self.current_user['html_url'],
                    'added_at': datetime.now().isoformat()
                }
                self.save_favorites()
                messagebox.showinfo("Успех", f"Пользователь @{username} добавлен в избранное!")
            else:
                messagebox.showinfo("Информация", f"Пользователь @{username} уже в избранном.")
        else:
            messagebox.showwarning("Предупреждение", "Сначала найдите пользователя для добавления в избранное.")
    
    def show_favorites(self):
        """Отображение избранных пользователей"""
        if not self.favorites:
            messagebox.showinfo("Информация", "Список избранных пользователей пуст.")
            return
        
        # Создаём новое окно для отображения избранных
        fav_window = tk.Toplevel(self.root)
        fav_window.title("Избранные пользователи GitHub")
        fav_window.geometry("600x400")
        
        # Список избранных
        ttk.Label(fav_window, text="Ваши избранные пользователи:", font=('Arial', 10, 'bold')).pack(pady=10)
        
        listbox_frame = ttk.Frame(fav_window)
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        fav_listbox = tk.Listbox(listbox_frame, yscrollcommand=scrollbar.set)
        fav_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=fav_listbox.yview)
        
        for user_data in self.favorites.values():
            display_text = f"@{user_data['login']} - {user_data['name'] if user_data['name'] else 'Без имени'}"
            fav_listbox.insert(tk.END, display_text)
        
        # Кнопка удаления из избранного
        def remove_favorite():
            selection = fav_listbox.curselection()
            if selection:
                selected = fav_listbox.get(selection[0])
                username = selected.split(' - ')[0].lstrip('@')
                if messagebox.askyesno("Подтверждение", f"Удалить @{username} из избранного?"):
                    del self.favorites[username]
                    self.save_favorites()
                    fav_listbox.delete(selection[0])
                    messagebox.showinfo("Успех", f"Пользователь @{username} удалён из избранного.")
        
        ttk.Button(fav_window, text="Удалить из избранного", command=remove_favorite).pack(pady=10)
        
        def open_profile():
            selection = fav_listbox.curselection()
            if selection:
                selected = fav_listbox.get(selection[0])
                username = selected.split(' - ')[0].lstrip('@')
                import webbrowser
                webbrowser.open(self.favorites[username]['html_url'])
        
        ttk.Button(fav_window, text="Открыть профиль в браузере", command=open_profile).pack(pady=5)

def main():
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()

if __name__ == "__main__":
    main()
