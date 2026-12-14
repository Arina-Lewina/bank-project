import json
import os


class Goal:
    def __init__(self, title, target_amount, category):
        self.title = title
        target_amount = float(target_amount)
        if target_amount <= 0:
            raise ValueError("Итоговая сумма должна быть больше нуля!")
        self.target_amount = target_amount
        self.current_balance = 0.0
        self.category = category
        self.status = "В процессе"
        self.notified_50_percent = False

    def add_funds(self, amount):
        if amount <= 0:
            print("Сумма должна быть больше нуля!")
            return

        self.current_balance += amount

        if self.current_balance >= self.target_amount:
            self.current_balance = self.target_amount
            self.status = "Выполнена"
            print(f"🎉 Поздравляем! Цель '{self.title}' полностью достигнута!")
        elif (
            self.current_balance >= (self.target_amount * 0.5)
            and not self.notified_50_percent
        ):
            print(
                f"🔥 Отличный прогресс! Вы накопили уже 50% на цель '{self.title}'!"
            )
            self.notified_50_percent = True

    def decrease_funds(self, amount):
        """Уменьшение баланса цели."""
        if amount <= 0:
            print("Сумма для снятия должна быть больше нуля!")
            return

        if amount > self.current_balance:
            print(
                f"Ошибка! Нельзя снять {amount:.2f}, на балансе только {self.current_balance:.2f}."
            )
            return

        self.current_balance -= amount

        # Если сняли деньги и баланс стал меньше итоговой суммы, снова "В процессе"
        if self.current_balance < self.target_amount:
            self.status = "В процессе"

        # Если баланс упал ниже 50%, разрешаем уведомление снова при повторном накоплении
        if self.current_balance < (self.target_amount * 0.5):
            self.notified_50_percent = False

        print(
            f"Снято {amount:.2f}. Текущий баланс цели '{self.title}': {self.current_balance:.2f}"
        )

    def get_progress(self):
        if self.target_amount == 0:
            return 100
        return (self.current_balance / self.target_amount) * 100

    def to_dict(self):
        return {
            "title": self.title,
            "target_amount": self.target_amount,
            "current_balance": self.current_balance,
            "category": self.category,
            "status": self.status,
            "notified_50_percent": self.notified_50_percent,
        }

    @classmethod
    def from_dict(cls, data):
        goal = cls(data["title"], data["target_amount"], data["category"])
        goal.current_balance = data["current_balance"]
        goal.status = data["status"]
        goal.notified_50_percent = data.get("notified_50_percent", False)
        return goal


class PiggyBank:
    def __init__(self, filename="goals.json"):
        self.filename = filename
        self.goals = self.load_data()

    def load_data(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return [Goal.from_dict(item) for item in data]
            except Exception as e:
                print(f"Ошибка загрузки файла: {e}")
                return []
        return []

    def save_data(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(
                    [goal.to_dict() for goal in self.goals],
                    f,
                    ensure_ascii=False,
                    indent=4,
                )
        except Exception as e:
            print(f"Ошибка сохранения: {e}")

    def add_goal(self):
        title = input("Введите название цели: ")
        try:
            target = float(input("Введите итоговую сумму: "))
            if target <= 0:
                print("Ошибка! Итоговая сумма должна быть больше нуля.")
                return
        except ValueError:
            print("Ошибка! Сумма должна быть числом.")
            return

        category = input("Введите категорию (например, Работа, Здоровье, Отдых): ")

        self.goals.append(Goal(title, target, category))
        self.save_data()
        print(f"Цель '{title}' успешно добавлена!")

    def show_goals(self):
        if not self.goals:
            print("Список целей пуст.")
            return

        print("\n--- ВАШИ ЦЕЛИ ---")
        for i, goal in enumerate(self.goals, 1):
            progress = goal.get_progress()
            print(f"{i}. [{goal.category}] {goal.title} | Статус: {goal.status}")
            print(
                f"   Баланс: {goal.current_balance:.2f} / {goal.target_amount:.2f} ({progress:.1f}%)"
            )

    def add_funds_to_goal(self):
        self.show_goals()
        try:
            idx = int(input("Выберите номер цели для пополнения: ")) - 1
            if 0 <= idx < len(self.goals):
                amount = float(input("Введите сумму для пополнения: "))
                self.goals[idx].add_funds(amount)
                self.save_data()
            else:
                print("Цели с таким номером не существует.")
        except ValueError:
            print("Ошибка! Введите корректное число.")

    def decrease_funds_to_goal(self):
        """Меню для уменьшения баланса цели."""
        self.show_goals()
        if not self.goals:
            return
        try:
            idx = int(input("Выберите номер цели для уменьшения баланса: ")) - 1
            if 0 <= idx < len(self.goals):
                amount = float(input("Введите сумму для снятия: "))
                self.goals[idx].decrease_funds(amount)
                self.save_data()
            else:
                print("Цели с таким номером не существует.")
        except ValueError:
            print("Ошибка! Введите корректное число.")

    def delete_goal(self):
        self.show_goals()
        try:
            idx = int(input("Выберите номер цели для удаления: ")) - 1
            if 0 <= idx < len(self.goals):
                deleted = self.goals.pop(idx)
                self.save_data()
                print(f"Цель '{deleted.title}' удалена.")
            else:
                print("Цели с таким номером не существует.")
        except ValueError:
            print("Ошибка! Введите корректное число.")

    def show_total_progress(self):
        if not self.goals:
            print("Нет целей для подсчета.")
            return

        total_target = sum(goal.target_amount for goal in self.goals)
        total_balance = sum(goal.current_balance for goal in self.goals)

        if total_target == 0:
            print("Общая сумма целей равна нулю.")
            return

        overall_progress = (total_balance / total_target) * 100
        print(f"\n📊 ОБЩИЙ ПРОГРЕСС ПО ВСЕМ ЦЕЛЯМ: {overall_progress:.1f}%")
        print(f"Накоплено: {total_balance:.2f} из {total_target:.2f}")


def main():
    piggy_bank = PiggyBank()

    while True:
        print("\n--- МЕНЮ КОПИЛКИ ---")
        print("1. Добавить новую цель")
        print("2. Посмотреть все цели")
        print("3. Пополнить баланс цели")
        print("4. Уменьшить баланс цели (снять средства)")
        print("5. Удалить цель")
        print("6. Посмотреть общий прогресс")
        print("0. Выход")

        choice = input("Выберите действие: ")

        if choice == "1":
            piggy_bank.add_goal()
        elif choice == "2":
            piggy_bank.show_goals()
        elif choice == "3":
            piggy_bank.add_funds_to_goal()
        elif choice == "4":
            piggy_bank.decrease_funds_to_goal()
        elif choice == "5":
            piggy_bank.delete_goal()
        elif choice == "6":
            piggy_bank.show_total_progress()
        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неверный ввод, попробуйте снова.")


if __name__ == "__main__":
    main()