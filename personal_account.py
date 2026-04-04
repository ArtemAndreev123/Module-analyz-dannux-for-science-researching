"""
Простейший модуль личного кабинета.
Содержит авторизацию и графический интерфейс в одном файле.
Пароли хранятся в памяти: admin/admin и user/pass.
"""

import hashlib
import tkinter as tk
from tkinter import ttk, messagebox

class User:
    """Обобщённая модель пользователя.

    Атрибут `role` определяет права, например 'admin' или 'user'.
    """

    def __init__(self, user_id: int, login: str, fio: str, email: str = "", role: str = "user"):
        self.id = user_id
        self.login = login
        self.fio = fio
        self.email = email
        self.role = role

    def is_admin(self) -> bool:
        return self.role.lower() == "admin"

    def __repr__(self) -> str:
        return f"User(id={self.id}, login={self.login!r}, fio={self.fio!r}, role={self.role!r})"


class SimpleAuth:
    """Памятная авторизация для демонстрации.

    Используется в GUI и может быть заменена на подключение к БД.
    """

    def __init__(self) -> None:
        # заранее подготовленные пары логин/хэш
        self._users: dict[str, str] = {
            "admin": hashlib.md5("admin".encode()).hexdigest(),
            "user": hashlib.md5("pass".encode()).hexdigest(),
        }
        self.current_user = None

    def _hash(self, password: str) -> str:
        return hashlib.md5(password.encode()).hexdigest()

    def login(self, login: str, password: str) -> bool:
        pwd = self._hash(password)
        if login in self._users and self._users[login] == pwd:
            # роль определяется по логину (можно расширить по словарю)
            role = "admin" if login.lower() == "admin" else "user"
            self.current_user = User(user_id=1, login=login, fio=login.capitalize(), role=role)
            return True
        return False

    def logout(self) -> None:
        self.current_user = None

    def is_authenticated(self) -> bool:
        return self.current_user is not None



class PersonalCabinet:
    """Простой текстовый доступ к профилю."""

    def __init__(self, auth: SimpleAuth) -> None:
        self.auth = auth

    def view_profile(self) -> None:
        if not self.auth.is_authenticated():
            print("Вы не авторизованы")
            return
        u = self.auth.current_user
        print("----- профиль -----")
        print(f"ФИО:   {u.fio}")
        print(f"Логин: {u.login}")
        print(f"Email: {u.email}")
        print("--------------------")

    def update_profile(self, fio: str | None = None, email: str | None = None) -> None:
        if not self.auth.is_authenticated():
            raise ValueError("Неавторизованный доступ")
        if fio:
            self.auth.current_user.fio = fio
        if email:
            self.auth.current_user.email = email
        print("Профиль обновлён")





class PersonalCabinetGUI:
    """Простой графический интерфейс личного кабинета.

    Если предоставлен параметр `master`, создаётся `Toplevel`, иначе — `Tk`.
   callback функция была передана для информирования хоста о входе/выходе.
    """

    def __init__(
        self,
        auth: SimpleAuth,
        master: tk.Widget | None = None,
        on_login: callable | None = None,
        on_logout: callable | None = None,
    ) -> None:
        self.auth = auth
        self.cabinet = PersonalCabinet(auth)
        self.on_login = on_login
        self.on_logout = on_logout
        if master is None:
            self.root = tk.Tk()
        else:
            self.root = tk.Toplevel(master)
        self.root.title("Личный кабинет")
        self._build_ui()

    def _build_ui(self) -> None:
        frm = ttk.Frame(self.root, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        self.status_var = tk.StringVar(value="Не авторизован")
        ttk.Label(frm, textvariable=self.status_var).pack(pady=5)

        btn_fr = ttk.Frame(frm)
        btn_fr.pack(pady=5)
        ttk.Button(btn_fr, text="Войти", command=self._show_login).grid(row=0, column=0, padx=5)
        ttk.Button(btn_fr, text="Профиль", command=self._show_profile).grid(row=0, column=1, padx=5)
        ttk.Button(btn_fr, text="Выйти", command=self._logout).grid(row=0, column=2, padx=5)

    def _update_status(self) -> None:
        if self.auth.is_authenticated():
            self.status_var.set(f"Вошёл {self.auth.current_user.fio}")
        else:
            self.status_var.set("Не авторизован")

    def _show_login(self) -> None:
        dlg = tk.Toplevel(self.root)
        dlg.title("Вход")
        dlg.grab_set()

        ttk.Label(dlg, text="Логин:").grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        login_entry = ttk.Entry(dlg)
        login_entry.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(dlg, text="Пароль:").grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        pwd_entry = ttk.Entry(dlg, show="*")
        pwd_entry.grid(row=1, column=1, pady=5, padx=5)

        status = ttk.Label(dlg, text="", foreground="red")
        status.grid(row=2, column=0, columnspan=2, pady=5)

        def do_login():
            if self.auth.login(login_entry.get(), pwd_entry.get()):
                self._update_status()
                if self.on_login:
                    self.on_login(self.auth.current_user)
                status.config(text="Успешно", foreground="green")
                dlg.destroy()
            else:
                status.config(text="Ошибка")

        ttk.Button(dlg, text="Войти", command=do_login).grid(row=3, column=0, padx=5, pady=5)
        ttk.Button(dlg, text="Отмена", command=dlg.destroy).grid(row=3, column=1, padx=5, pady=5)

    def _show_profile(self) -> None:
        if not self.auth.is_authenticated():
            messagebox.showwarning("Ошибка", "Сначала войдите")
            return
        u = self.auth.current_user
        info = f"ФИО: {u.fio}\nЛогин: {u.login}\nEmail: {u.email}"
        messagebox.showinfo("Профиль", info)

    def _logout(self) -> None:
        self.auth.logout()
        self._update_status()
        if self.on_logout:
            self.on_logout()

    def run(self) -> None:
        self._update_status()
        # если это отдельное окно (Tk), запускаем mainloop
        if isinstance(self.root, tk.Tk):
            self.root.mainloop()




if __name__ == "__main__":
    auth = SimpleAuth()
    PersonalCabinetGUI(auth).run()