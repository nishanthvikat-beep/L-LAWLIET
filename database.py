
import sqlite3
import bcrypt

DB_NAME = "myai.db"


def connect():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = connect()

    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        FOREIGN KEY(chat_id) REFERENCES chats(id)
    );
    """)

    columns = [
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(chats)"
        ).fetchall()
    ]

    if "personality" not in columns:
        conn.execute("""
            ALTER TABLE chats
            ADD COLUMN personality TEXT NOT NULL
            DEFAULT 'Intelligent'
        """)

    if "custom_instructions" not in columns:
        conn.execute("""
            ALTER TABLE chats
            ADD COLUMN custom_instructions TEXT NOT NULL DEFAULT ''
        """)

    conn.commit()
    conn.close()



def register_user(username, password):
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    conn = connect()

    try:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash.decode("utf-8"))
        )
        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_user(username, password):
    conn = connect()

    try:
        user = conn.execute(
            "SELECT id, password_hash FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if user and bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8")
        ):
            return user["id"]

        return None

    finally:
        conn.close()


def create_chat(user_id):
    conn = connect()

    cursor = conn.execute(
        "INSERT INTO chats (user_id, title) VALUES (?, ?)",
        (user_id, "New Chat")
    )

    conn.commit()
    chat_id = cursor.lastrowid
    conn.close()

    return chat_id


def get_chats(user_id):
    conn = connect()

    chats = conn.execute(
        """SELECT id, title, personality
           FROM chats
           WHERE user_id = ?
           ORDER BY id DESC""",
        (user_id,)
    ).fetchall()

    conn.close()
    return chats


def get_chat_personality(chat_id, user_id):
    conn = connect()

    chat = conn.execute(
        """SELECT personality FROM chats
           WHERE id = ? AND user_id = ?""",
        (chat_id, user_id)
    ).fetchone()

    conn.close()

    return chat["personality"] if chat else "Intelligent"


def set_chat_personality(chat_id, user_id, personality):
    conn = connect()

    conn.execute(
        """UPDATE chats SET personality = ?
           WHERE id = ? AND user_id = ?""",
        (personality, chat_id, user_id)
    )

    conn.commit()
    conn.close()


def get_custom_instructions(chat_id, user_id):
    conn = connect()

    chat = conn.execute(
        """SELECT custom_instructions FROM chats
           WHERE id = ? AND user_id = ?""",
        (chat_id, user_id)
    ).fetchone()

    conn.close()

    return chat["custom_instructions"] if chat else ""


def set_custom_instructions(chat_id, user_id, instructions):
    conn = connect()

    conn.execute(
        """UPDATE chats SET custom_instructions = ?
           WHERE id = ? AND user_id = ?""",
        (instructions, chat_id, user_id)
    )

    conn.commit()
    conn.close()


def get_messages(chat_id, user_id):
    conn = connect()

    messages = conn.execute("""
        SELECT messages.role, messages.content
        FROM messages
        JOIN chats ON messages.chat_id = chats.id
        WHERE messages.chat_id = ? AND chats.user_id = ?
        ORDER BY messages.id
    """, (chat_id, user_id)).fetchall()

    conn.close()
    return messages


def add_message(chat_id, user_id, role, content):
    conn = connect()

    conn.execute("""
        INSERT INTO messages (chat_id, role, content)
        SELECT id, ?, ?
        FROM chats
        WHERE id = ? AND user_id = ?
    """, (role, content, chat_id, user_id))

    conn.commit()
    conn.close()


def rename_chat(chat_id, user_id, title):
    conn = connect()

    conn.execute(
        """UPDATE chats SET title = ?
           WHERE id = ? AND user_id = ?""",
        (title, chat_id, user_id)
    )

    conn.commit()
    conn.close()
def delete_chat(chat_id, user_id):

    conn = connect()

    try:
        # Check that this chat belongs to the user
        cursor = conn.execute(
            "SELECT id FROM chats WHERE id = ? AND user_id = ?",
            (chat_id, user_id)
        )

        if cursor.fetchone() is None:
            return False

        # Delete messages first
        conn.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )

        # Delete the chat
        conn.execute(
            "DELETE FROM chats WHERE id = ? AND user_id = ?",
            (chat_id, user_id)
        )

        conn.commit()
        return True

    finally:
        conn.close()
        def get_user_statistics():
            conn = connect()

    try:
        total_users = conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        total_chats = conn.execute(
            "SELECT COUNT(*) FROM chats"
        ).fetchone()[0]

        active_users = conn.execute(
            "SELECT COUNT(DISTINCT user_id) FROM chats"
        ).fetchone()[0]

        return {
            "total_users": total_users,
            "total_chats": total_chats,
            "active_users": active_users
        }

    finally:
        conn.close()
