import math

def task1():
    print("=== ЗАДАЧА 1 ===")
    # Вхідні дані (Варіант 20)
    P = 85000.0     # Сума позики
    r1 = 0.024      # Річна номінальна ставка по позиці (2.4%)
    n = 2.5         # Кількість років
    r2 = 0.036      # Річна ставка банку для фонду (3.6%)
    m = 4           # Квартальне нарахування відсотків
    p = 2           # Піврічні внески (2 рази на рік)

    # Розрахунок відсотків по позиці за один період (півроку)
    loan_interest_per_period = P * (r1 / p)

    # Розрахунок регулярного внеску до фонду (R)
    # Ефективна ставка за період внеску (півроку)
    num = (1.0 + r2 / m) ** (m / p) - 1.0
    # Загальний множник нарощення за весь час
    den = (1.0 + r2 / m) ** (m * n) - 1.0
    R = P * (num / den)

    total_periods = int(n * p)
    total_accumulated = 0.0
    total_loan_interest = 0.0
    total_annuity = 0.0

    print("-" * 105)
    print(f"{'Період':<10} {'Відсотки (Позика)':<20} {'Внесок (R)':<20} {'Ануїтет':<20} {'Накопичено у фонді':<25}")
    print("-" * 105)

    for t in range(1, total_periods + 1):
        # Загальний ануїтет (витрати підприємця) = відсотки по позиці + внесок у фонд
        annuity = loan_interest_per_period + R

        # Майбутня вартість конкретного внеску наприкінці терміну n
        accumulated_R = R * ((1.0 + r2 / m) ** (m * (n - t / p)))

        total_loan_interest += loan_interest_per_period
        total_annuity += annuity
        total_accumulated += accumulated_R

        print(f"{t:<10} {loan_interest_per_period:<20.2f} {R:<20.2f} {annuity:<20.2f} {accumulated_R:<25.2f}")

    print("-" * 105)
    print(f"{'Сума':<10} {total_loan_interest:<20.2f} {R * total_periods:<20.2f} {total_annuity:<20.2f} {total_accumulated:<25.2f}\n")


def task2():
    print("=== ЗАДАЧА 2 ===")
    # Вхідні дані (Варіант 20)
    P = 35000.0     # Сума позики
    r = 0.04        # Річна процентна ставка (4.0%)
    A = 7000.0      # Щорічний ануїтетний платіж

    # Знаходимо час n (років) до повного погашення
    if P * r >= A:
        print("Борг неможливо погасити, відсотки перевищують платіж!")
        return
        
    n_exact = -math.log(1 - (P * r) / A) / math.log(1 + r)
    n_periods = math.ceil(n_exact) # Округлюємо до більшого цілого

    print(f"Точний розрахунковий час: {n_exact:.3f} років")
    print(f"Кількість фактичних платежів: {n_periods}\n")

    balance = P

    print("-" * 95)
    print(f"{'Період':<10} {'Ануїтет':<20} {'Відсотки':<20} {'Амортизац. платіж':<25} {'Залишок боргу':<20}")
    print("-" * 95)

    for t in range(1, n_periods + 1):
        interest = balance * r

        # Останній платіж є коригуючим (зазвичай меншим за стандартний ануїтет)
        if t == n_periods:
            principal_payment = balance
            current_annuity = principal_payment + interest
            balance = 0.0
        else:
            current_annuity = A
            principal_payment = current_annuity - interest
            balance -= principal_payment

        print(f"{t:<10} {current_annuity:<20.2f} {interest:<20.2f} {principal_payment:<25.2f} {abs(balance):<20.2f}")

    print("-" * 95)

if __name__ == '__main__':
    task1()
    task2()