# app/crud.py
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload, joinedload
from database.models import Role, User, Lists, Note, Subscription
from app.security import hash_password
from sqlalchemy.exc import IntegrityError


# ---------- Role ----------
def create_role(db: Session, name: str) -> Role:
    role = Role(name=name)
    db.add(role)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"Роль '{name}' уже существует") from e
    db.refresh(role)
    return role


def get_role(db: Session, role_id: int) -> Role | None:
    return db.get(Role, role_id)


# ---------- User ----------
def create_user(
    db: Session,
    username: str,
    email: str,
    password: str,
    role_id: int = 2,
) -> User:
    db_user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        role_id=role_id,
    )
    db.add(db_user)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        msg = str(e.orig)
        if "username" in msg:
            raise ValueError(f"Username '{username}' уже занят") from e
        if "email" in msg:
            raise ValueError(f"Email '{email}' уже занят") from e
        raise
    db.refresh(db_user)
    return db_user


def get_user_by_email(db: Session, email: str) -> User | None:
    stmt = select(User).where(User.email == email).options(joinedload(User.role))
    return db.scalars(stmt).first()


def get_user_by_username(db: Session, username: str) -> User | None:
    stmt = select(User).where(User.username == username).options(joinedload(User.role))
    return db.scalars(stmt).first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def get_all_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    stmt = select(User).options(joinedload(User.role)).order_by(User.user_id).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def update_user(db: Session, user_id: int, *, username=None, email=None, role_id=None) -> User | None:
    user = db.get(User, user_id)
    if not user:
        return None
    if username is not None:
        user.username = username
    if email is not None:
        user.email = email
    if role_id is not None:
        user.role_id = role_id
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise ValueError("Username или email уже занят") from e
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: int) -> bool:
    user = db.get(User, user_id)
    if user:
        db.delete(user)
        db.commit()
        return True
    return False


# ---------- Lists ----------
def create_list(db: Session, title: str) -> Lists:
    lst = Lists(title=title)
    db.add(lst)
    db.commit()
    db.refresh(lst)
    return lst


def get_list(db: Session, list_id: int) -> Lists | None:
    return db.get(Lists, list_id)


def get_all_lists(db: Session) -> list[Lists]:
    stmt = select(Lists).order_by(Lists.title)
    return list(db.scalars(stmt).all())


def update_list(db: Session, list_id: int, new_title: str) -> Lists | None:
    lst = db.get(Lists, list_id)
    if lst:
        lst.title = new_title
        db.commit()
        db.refresh(lst)
    return lst


def delete_list(db: Session, list_id: int) -> bool:
    lst = db.get(Lists, list_id)
    if lst:
        db.delete(lst)
        db.commit()
        return True
    return False


# ---------- Note ----------
def create_note(db: Session, user_id: int, list_id: int, title: str,
                author: str, review: str | None = None) -> Note:
    note = Note(
        user_id=user_id,
        list_id=list_id,
        title=title,
        author=author,
        review=review,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def get_note(db: Session, note_id: int) -> Note | None:
    return db.get(Note, note_id)


def update_note(db: Session, note_id: int, *, title=None, author=None, review=None) -> Note | None:
    note = db.get(Note, note_id)
    if note:
        if title is not None:
            note.title = title
        if author is not None:
            note.author = author
        if review is not None:
            note.review = review
        db.commit()
        db.refresh(note)
    return note


def delete_note(db: Session, note_id: int) -> bool:
    note = db.get(Note, note_id)
    if note:
        db.delete(note)
        db.commit()
        return True
    return False

def get_all_notes(db: Session, skip: int = 0, limit: int = 100) -> list[Note]:
    stmt = select(Note).order_by(Note.note_id).offset(skip).limit(limit)
    return db.scalars(stmt).all()

def get_notes_by_user(db: Session, user_id: int) -> list[Note]:
    stmt = select(Note).where(Note.user_id == user_id).order_by(Note.note_id)
    return list(db.scalars(stmt).all())


def get_notes_by_list(db: Session, list_id: int) -> list[Note]:
    stmt = select(Note).where(Note.list_id == list_id).order_by(Note.note_id)
    return list(db.scalars(stmt).all())


# ---------- Subscription ----------
def create_subscription(db: Session, user_id: int, list_id: int) -> Subscription:
    sub = Subscription(user_id=user_id, list_id=list_id)
    db.add(sub)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        msg = str(e.orig)
        if "subscriptions_pkey" in msg:
            raise ValueError("Пользователь уже подписан на этот список") from e
        raise ValueError("Пользователь или список не существует") from e
    db.refresh(sub)
    return sub


def get_subscription(db: Session, user_id: int, list_id: int) -> Subscription | None:
    return db.get(Subscription, (user_id, list_id))


def delete_subscription(db: Session, user_id: int, list_id: int) -> bool:
    sub = db.get(Subscription, (user_id, list_id))
    if sub:
        db.delete(sub)
        db.commit()
        return True
    return False


def get_user_subscriptions(db: Session, user_id: int) -> list[Lists]:
    stmt = (
        select(Lists)
        .join(Subscription, Subscription.list_id == Lists.list_id)
        .where(Subscription.user_id == user_id)
        .order_by(Lists.title)
    )
    return list(db.scalars(stmt).all())


def get_list_subscribers(db: Session, list_id: int) -> list[User]:
    stmt = (
        select(User)
        .join(Subscription, Subscription.user_id == User.user_id)
        .where(Subscription.list_id == list_id)
        .order_by(User.username)
    )
    return list(db.scalars(stmt).all())

# from sqlalchemy import select
# from sqlalchemy.orm import Session, selectinload, joinedload
# from app.db import engine
# from app.models import Base, Role, User, Lists, Note, Subscription
# from app.security import hash_password
# from sqlalchemy.exc import IntegrityError

# # ---------- CRUD для Role ----------
# def create_role(name: str) -> Role:
#     with Session(engine) as session: # открыть сессию
#         role = Role(name=name)# Transient - объект в памяти
#         session.add(role)#добавить объект в Session (пометить на добавление в БД).
#         #Pending — сессия знает о нём
#         # Persistent
#         try:
#             session.commit()#завершает текущую транзакцию, делая все изменения постоянными
#         except IntegrityError as e:
#             session.rollback()
#             raise ValueError(f"Роль '{name}' уже существует") from e
#         session.refresh(role) #заново загрузить объект из БД       
#         return role # объект Detached, но с данными

# def get_role(role_id: int) -> Role | None:
#     with Session(engine) as session:
#         return session.get(Role, role_id) 
#     #Сначала смотрит в identity map (кэш сессии). Если объект с этим PK уже загружен — вернёт его без SQL.
#     #Если нет — генерирует 
#     #объект Detached после return
#     #получить объект по значению первичного ключа

# def update_role(role_id: int, new_name: str) -> Role | None:
#     with Session(engine) as session:
#         role = session.get(Role, role_id)  # загрузили Persistent-объект
#         if role:
#             role.name = new_name
#             try:
#                 session.commit()
#             except IntegrityError as e:
#                 session.rollback()
#                 raise ValueError(f"Роль с именем '{new_name}' уже существует") from e
#             session.refresh(role)
#         return role

# def delete_role(role_id: int) -> bool:
#     with Session(engine) as session:
#         role = session.get(Role, role_id)
#         if role:
#             session.delete(role)#пометить объект на удаление
#             #завершает текущую транзакцию, делая все изменения постоянными
#             session.commit()
#             return True
#         return False

# def get_all_users_with_role() -> list[User]:
#     """Все пользователи с ролями """
#     with Session(engine) as session:
#                                 # жадная загрузка: 
#                                 # сразу подтянуть связанные роли одним JOIN-запросом
#         stmt = select(User).options(joinedload(User.role)).order_by(User.user_id)
#         return list(session.scalars(stmt).all()) #выполняет запрос, возвращает объекты User

# # ---------- CRUD для User ----------
# def create_user(username: str, email: str, password: str, role_id: int) -> User:
#     with Session(engine) as session:
#         user = User(
#             username=username,
#             email=email,
#             password_hash=hash_password(password),
#             role_id=role_id
#         )
#         session.add(user)
#         try:
#             session.commit()
#         except IntegrityError as e:
#             session.rollback()
#             msg = str(e.orig)
#             if "username" in msg:
#                 raise ValueError(f"Username '{username}' уже занят") from e
#             if "email" in msg:
#                 raise ValueError(f"Email '{email}' уже занят") from e
#             if "role_id" in msg:
#                 raise ValueError(f"Роли с id={role_id} не существует") from e
#             raise
#         session.refresh(user)
#         return user

# def get_user_by_id(user_id: int) -> User | None:
#     with Session(engine) as session:
#         return session.get(User, user_id) # если после return обратиться к user.role, будет DetachedInstanceError


# def get_user_by_email(email: str) -> User | None:
#     with Session(engine) as session:
#         stmt = (
#             select(User)
#             .where(User.email == email)
#             .options(joinedload(User.role))
#         )
#         return session.scalars(stmt).first()


# def get_user_by_username(username: str) -> User | None:
#     with Session(engine) as session:
#         stmt = (
#             select(User)
#             .where(User.username == username)
#             .options(joinedload(User.role))
#         )
#         return session.scalars(stmt).first()

# def update_user(user_id: int, *, username=None, email=None, role_id=None) -> User | None:
#     with Session(engine) as session:
#         user = session.get(User, user_id)
#         if not user:
#             return None
#         if username is not None:
#             user.username = username
#         if email is not None:
#             user.email = email
#         if role_id is not None:
#             user.role_id = role_id
#         try:
#             session.commit()
#         except IntegrityError as e:
#             session.rollback()
#             raise ValueError("Username или email уже занят") from e
#         session.refresh(user)
#         return user

# def delete_user(user_id: int) -> bool:
#     with Session(engine) as session:
#         user = session.get(User, user_id)
#         if user:
#             session.delete(user)
#             session.commit()
#             return True
#         return False

# # ---------- CRUD для Lists ----------
# def create_list(title: str) -> Lists:
#     with Session(engine) as session:
#         lst = Lists(title=title)
#         session.add(lst)
#         session.commit()
#         session.refresh(lst)
#         return lst

# def get_list(list_id: int) -> Lists | None:
#     with Session(engine) as session:
#         return session.get(Lists, list_id)

# def get_all_lists() -> list[Lists]:
#     """Все списки, отсортированные по названию."""
#     with Session(engine) as session:
#         stmt = select(Lists).order_by(Lists.title)
#         return list(session.scalars(stmt).all())

# def update_list(list_id: int, new_title: str) -> Lists | None:
#     with Session(engine) as session:
#         lst = session.get(Lists, list_id)
#         if lst:
#             lst.title = new_title
#             session.commit()
#             session.refresh(lst)
#         return lst

# def delete_list(list_id: int) -> bool:
#     with Session(engine) as session:
#         lst = session.get(Lists, list_id)
#         if lst:
#             session.delete(lst)
#             session.commit()
#             return True
#         return False

# def search_lists_by_title(query: str) -> list[Lists]:
#     """Поиск списков по подстроке в названии"""
#     with Session(engine) as session:
#         stmt = select(Lists).where(Lists.title.ilike(f"%{query}%")).order_by(Lists.title)
#         return list(session.scalars(stmt).all())

# def get_list_with_notes(list_id: int) -> Lists | None:
#     """Список вместе со всеми его заметками"""
#     with Session(engine) as session:
#         stmt = (
#             select(Lists)
#             .where(Lists.list_id == list_id)
#             .options(selectinload(Lists.notes))# Делает два SQL-запроса
#         )
#         return session.scalars(stmt).first()

# def get_list_with_notes_and_authors(list_id: int) -> Lists | None:
#     """Список + заметки + их авторы"""
#     with Session(engine) as session:
#         stmt = (
#             select(Lists)
#             .where(Lists.list_id == list_id)
#             .options(
                
#                 selectinload(Lists.notes).joinedload(Note.user)
#                  #  жадная загрузка заметок
#             )
#         )
#         return session.scalars(stmt).first()

# # ---------- CRUD для Note ----------
# def create_note(user_id: int, list_id: int, title: str, author: str, review: str | None = None) -> Note:
#     with Session(engine) as session:
#         note = Note(
#             user_id=user_id,
#             list_id=list_id,
#             title=title,
#             author=author,
#             review=review
#         )
#         session.add(note)
#         session.commit()
#         session.refresh(note)
#         return note

# def get_note(note_id: int) -> Note | None:
#     with Session(engine) as session:
#         return session.get(Note, note_id)

# def update_note(note_id: int, *, title=None, author=None, review=None) -> Note | None:
#     with Session(engine) as session:
#         note = session.get(Note, note_id)
#         if note:
#             if title is not None:
#                 note.title = title
#             if author is not None:
#                 note.author = author
#             if review is not None:
#                 note.review = review
#             try:
#                 session.commit()
#             except IntegrityError as e:
#                 session.rollback()
#                 raise ValueError("Не удалось обновить заметку") from e
        
#             session.refresh(note)
#         return note

# def delete_note(note_id: int) -> bool:
#     with Session(engine) as session:
#         note = session.get(Note, note_id)
#         if note:
#             session.delete(note)
#             session.commit()
#             return True
#         return False

# def get_notes_by_list(list_id: int) -> list[Note]:
#     """Все заметки конкретного списка."""
#     with Session(engine) as session:
#         stmt = select(Note).where(Note.list_id == list_id).order_by(Note.note_id)
#         return list(session.scalars(stmt).all())


# def get_notes_by_user(user_id: int) -> list[Note]:
#     """Все заметки конкретного пользователя."""
#     with Session(engine) as session:
#         stmt = select(Note).where(Note.user_id == user_id).order_by(Note.note_id)
#         return list(session.scalars(stmt).all())

# def get_note_with_author(note_id: int) -> Note | None:
#     """Заметка вместе с автором (joinedload)."""
#     with Session(engine) as session:
#         stmt = (
#             select(Note)
#             .where(Note.note_id == note_id)
#             .options(joinedload(Note.user))
#         )
#         return session.scalars(stmt).first()

# # ---------- CRUD для Subscription ----------
# def create_subscription(user_id: int, list_id: int) -> Subscription:
#     with Session(engine) as session:
#         sub = Subscription(user_id=user_id, list_id=list_id)
#         session.add(sub)
#         try:
#             session.commit()
#         except  IntegrityError()as e:
#                 session.rollback()
#                 msg = str(e.orig)
#                 if "subscriptions_pkey" in msg:
#                     raise ValueError(f"Пользователь уже подписан на этот список") from e
#                 raise ValueError(f"Пользователь или список не сущ-т") from e
#         session.refresh(sub)
#         return sub

# def get_subscription(user_id: int, list_id: int) -> Subscription | None:
#     with Session(engine) as session:
#         return session.get(Subscription, (user_id, list_id))

# def delete_subscription(user_id: int, list_id: int) -> bool:
#     with Session(engine) as session:
#         sub = session.get(Subscription, (user_id, list_id))
#         if sub:
#             session.delete(sub)
#             session.commit()
#             return True
#         return False

# def get_user_subscriptions(user_id: int) -> list[Lists]:
#     """Списки, на которые подписан пользователь."""
#     with Session(engine) as session:
#         stmt = (
#             select(Lists)
#             .join(Subscription, Subscription.list_id == Lists.list_id)
#             .where(Subscription.user_id == user_id)
#             .order_by(Lists.title)
#         )
#         return list(session.scalars(stmt).all())

# def get_list_subscribers(list_id: int) -> list[User]:
#     """Пользователи, подписанные на список (для админа и рассылки уведомлений)."""
#     with Session(engine) as session:
#         stmt = (
#             select(User)
#             .join(Subscription, Subscription.user_id == User.user_id)
#             .where(Subscription.list_id == list_id)
#             .order_by(User.username)
#         )
#         return list(session.scalars(stmt).all())