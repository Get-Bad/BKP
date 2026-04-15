"""
Скрипт для заполнения базы тестовыми данными.
Запуск: python seed.py
"""
from app.database import SessionLocal, engine, Base
from app.models import *  # noqa
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.models.study_group import StudyGroup, group_members
from app.models.discipline import Discipline
from app.models.assignment import Assignment, AssignmentStatus

Base.metadata.create_all(bind=engine)

db = SessionLocal()

# ─── Администратор ────────────────────────────────────────────────────────────
admin = User(
    full_name="Шулапов Никита Сергеевич",
    email="shulapov@uni.ru",
    password_hash=hash_password("admin123"),
    role=UserRole.admin,
)
db.add(admin)
db.commit()

# ─── Преподаватели ────────────────────────────────────────────────────────────
teachers_data = [
    ("Докучаев Владимир Анатольевич",    "dokuchaev@uni.ru"),
    ("Гадасин Денис Вадимович",          "gadasin@uni.ru"),
    ("Беленькая Марина Наумовна",        "belenkaya@uni.ru"),
    ("Маклачкова Виктория Валентиновна", "maklachkova@uni.ru"),
    ("Таньков Олег Иванович",            "tankov@uni.ru"),
]
teachers = []
for name, email in teachers_data:
    t = User(full_name=name, email=email, password_hash=hash_password("teacher123"), role=UserRole.teacher)
    db.add(t)
    teachers.append(t)
db.commit()

dokuchaev, gadasin, belenkaya, maklachkova, tankov = teachers

# ─── Дисциплины ───────────────────────────────────────────────────────────────
disc1 = Discipline(name="Программно-конфигурируемая архитектура приложений и инфраструктуры")
disc1.teachers = [dokuchaev, maklachkova]

disc2 = Discipline(name="Технологии и средства облачных сервисов")
disc2.teachers = [gadasin]

disc3 = Discipline(name="Управление и администрирование информационных систем")
disc3.teachers = [belenkaya]

disc4 = Discipline(name="Безопасность жизнедеятельности")
disc4.teachers = [tankov]

db.add_all([disc1, disc2, disc3, disc4])
db.commit()

# ─── Студенты ─────────────────────────────────────────────────────────────────
students_bst2201 = [
    ("Алексеев Дмитрий Сергеевич",       "alekseev.d@uni.ru"),
    ("Баранова Елена Игоревна",           "baranova.e@uni.ru"),
    ("Васильев Андрей Олегович",          "vasiliev.a@uni.ru"),
    ("Горбунова Ксения Александровна",    "gorbunova.k@uni.ru"),
    ("Дмитриев Павел Викторович",         "dmitriev.p@uni.ru"),
    ("Егорова Анастасия Михайловна",      "egorova.a@uni.ru"),
    ("Жуков Артём Николаевич",            "zhukov.a@uni.ru"),
    ("Захарова Юлия Евгеньевна",          "zakharova.yu@uni.ru"),
    ("Иванов Кирилл Дмитриевич",          "ivanov.k@uni.ru"),
    ("Козлова Полина Андреевна",          "kozlova.p@uni.ru"),
    ("Лебедев Максим Артёмович",          "lebedev.m@uni.ru"),
    ("Макарова Дарья Игоревна",           "makarova.d@uni.ru"),
    ("Никитин Роман Алексеевич",          "nikitin.r@uni.ru"),
    ("Орлова Виктория Владимировна",      "orlova.v@uni.ru"),
    ("Петров Илья Сергеевич",             "petrov.i@uni.ru"),
    ("Романова Мария Константиновна",     "romanova.m@uni.ru"),
    ("Сидоров Вадим Дмитриевич",          "sidorov.v@uni.ru"),
    ("Тихонова Алина Павловна",           "tikhonova.a@uni.ru"),
    ("Фёдоров Александр Евгеньевич",      "fedorov.a@uni.ru"),
    ("Хомякова Надежда Романовна",        "khomyakova.n@uni.ru"),
]

students_bst2202 = [
    ("Цветков Денис Алексеевич",          "tsvetkov.d@uni.ru"),
    ("Чернова Валерия Олеговна",          "chernova.v@uni.ru"),
    ("Шевченко Игорь Андреевич",          "shevchenko.i@uni.ru"),
    ("Щербакова Ирина Сергеевна",         "shcherbakova.i@uni.ru"),
    ("Яковлев Антон Владимирович",        "yakovlev.a@uni.ru"),
    ("Абрамова Светлана Дмитриевна",      "abramova.s@uni.ru"),
    ("Белов Евгений Игоревич",            "belov.e@uni.ru"),
    ("Быкова Наталья Алексеевна",         "bykova.n@uni.ru"),
    ("Виноградов Михаил Павлович",        "vinogradov.m@uni.ru"),
    ("Гаврилова Екатерина Андреевна",     "gavrilova.e@uni.ru"),
    ("Дёмина Ольга Николаевна",           "dyomina.o@uni.ru"),
    ("Ершов Тимур Олегович",              "ershov.t@uni.ru"),
    ("Зайцева Оксана Сергеевна",          "zaytseva.o@uni.ru"),
    ("Крылов Артур Максимович",           "krylov.a@uni.ru"),
    ("Кузнецова Алина Ивановна",          "kuznetsova.a@uni.ru"),
    ("Ларионов Сергей Геннадьевич",       "larionov.s@uni.ru"),
    ("Мартынова Людмила Дмитриевна",      "martynova.l@uni.ru"),
    ("Михайлов Николай Евгеньевич",       "mikhaylov.n@uni.ru"),
    ("Морозова Анна Вячеславовна",        "morozova.a@uni.ru"),
    ("Назаров Владислав Олегович",        "nazarov.v@uni.ru"),
]

students_bst2203 = [
    ("Новикова Татьяна Александровна",    "novikova.t@uni.ru"),
    ("Осипов Артём Сергеевич",            "osipov.a@uni.ru"),
    ("Павлова Инна Владимировна",         "pavlova.i@uni.ru"),
    ("Поляков Данил Алексеевич",          "polyakov.d@uni.ru"),
    ("Рыбакова Кристина Андреевна",       "rybakova.k@uni.ru"),
    ("Савельев Руслан Игоревич",          "savelyev.r@uni.ru"),
    ("Семёнова Мария Дмитриевна",         "semyonova.m@uni.ru"),
    ("Смирнов Алексей Николаевич",        "smirnov.a@uni.ru"),
    ("Соколова Валентина Евгеньевна",     "sokolova.v@uni.ru"),
    ("Степанов Борис Павлович",           "stepanov.b@uni.ru"),
    ("Тарасова Вероника Олеговна",        "tarasova.v@uni.ru"),
    ("Трофимов Юрий Сергеевич",           "trofimov.yu@uni.ru"),
    ("Уварова Диана Максимовна",          "uvarova.d@uni.ru"),
    ("Фролов Константин Дмитриевич",      "frolov.k@uni.ru"),
    ("Харитонова Анжелика Владимировна",  "kharitonova.a@uni.ru"),
    ("Цыганов Илья Андреевич",            "tsyganov.i@uni.ru"),
    ("Черепанов Антон Геннадьевич",       "cherepanov.a@uni.ru"),
    ("Шилова Кира Алексеевна",            "shilova.k@uni.ru"),
    ("Юдина Галина Николаевна",           "yudina.g@uni.ru"),
    ("Яшина Людмила Сергеевна",           "yashina.l@uni.ru"),
]

students_bst2204 = [
    ("Агафонов Виктор Дмитриевич",        "agafonov.v@uni.ru"),
    ("Андреева Кристина Олеговна",        "andreeva.k@uni.ru"),
    ("Архипов Денис Сергеевич",           "arkhipov.d@uni.ru"),
    ("Беляева Наталья Андреевна",         "belyaeva.n@uni.ru"),
    ("Бобров Евгений Алексеевич",         "bobrov.e@uni.ru"),
    ("Борисова Оксана Дмитриевна",        "borisova.o@uni.ru"),
    ("Бурцев Максим Игоревич",            "burtsev.m@uni.ru"),
    ("Веселова Анна Владимировна",        "veselova.a@uni.ru"),
    ("Волков Дмитрий Сергеевич",          "volkov.d@uni.ru"),
    ("Гончарова Елена Геннадьевна",       "goncharova.e@uni.ru"),
    ("Громов Артём Алексеевич",           "gromov.a@uni.ru"),
    ("Гусева Ирина Дмитриевна",           "guseva.i@uni.ru"),
    ("Давыдов Николай Павлович",          "davydov.n@uni.ru"),
    ("Данилова Светлана Олеговна",        "danilova.s@uni.ru"),
    ("Денисов Владимир Сергеевич",        "denisov.v@uni.ru"),
    ("Дубровина Кристина Андреевна",      "dubrovina.k@uni.ru"),
    ("Евсеев Роман Дмитриевич",           "evseev.r@uni.ru"),
    ("Елисеева Юлия Геннадьевна",         "eliseeva.yu@uni.ru"),
    ("Ефремов Антон Алексеевич",          "efremov.a@uni.ru"),
    ("Жданова Наталья Сергеевна",         "zhdanova.n@uni.ru"),
]

def create_students(data):
    result = []
    for name, email in data:
        s = User(full_name=name, email=email, password_hash=hash_password("student123"), role=UserRole.student)
        db.add(s)
        result.append(s)
    return result

s2201 = create_students(students_bst2201)
s2202 = create_students(students_bst2202)
s2203 = create_students(students_bst2203)
s2204 = create_students(students_bst2204)
db.commit()

# ─── Учебные группы ───────────────────────────────────────────────────────────
all_discs = [disc1, disc2, disc3, disc4]

groups_data = [
    ("БСТ2201", 4, s2201),
    ("БСТ2202", 4, s2202),
    ("БСТ2203", 4, s2203),
    ("БСТ2204", 4, s2204),
]

for name, course, students in groups_data:
    g = StudyGroup(name=name, course=course)
    g.disciplines = all_discs
    db.add(g)
    db.flush()
    db.execute(group_members.insert().values([
        {"group_id": g.id, "user_id": s.id} for s in students
    ]))

db.commit()
db.close()

print("✓ База данных заполнена")
print()
print("  Администратор:")
print("    shulapov@uni.ru       / admin123")
print()
print("  Преподаватели (пароль: teacher123):")
print("    dokuchaev@uni.ru      — Докучаев В.А.")
print("    gadasin@uni.ru        — Гадасин Д.В.")
print("    belenkaya@uni.ru      — Беленькая М.Н.")
print("    maklachkova@uni.ru    — Маклачкова В.В.")
print("    tankov@uni.ru         — Таньков О.И.")
print()
print("  Студенты (пароль: student123) — по 20 в каждой группе:")
print("    БСТ2201: alekseev.d@uni.ru ... khomyakova.n@uni.ru")
print("    БСТ2202: tsvetkov.d@uni.ru ... nazarov.v@uni.ru")
print("    БСТ2203: novikova.t@uni.ru ... yashina.l@uni.ru")
print("    БСТ2204: agafonov.v@uni.ru ... zhdanova.n@uni.ru")
