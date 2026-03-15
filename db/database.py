import sqlite3
from config import DB_PATH, CATEGORY_GROUPS

SCHEMA = """
CREATE TABLE IF NOT EXISTS businesses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT DEFAULT '',
    category_group TEXT DEFAULT '',
    address TEXT DEFAULT '',
    area TEXT DEFAULT '',
    phone TEXT DEFAULT '',
    whatsapp TEXT DEFAULT '',
    has_website INTEGER DEFAULT 0,
    website_url TEXT DEFAULT '',
    google_maps_url TEXT DEFAULT '',
    google_place_id TEXT DEFAULT '',
    google_rating REAL,
    status TEXT DEFAULT 'new',
    priority TEXT DEFAULT 'warm',
    lead_score INTEGER DEFAULT 0,
    source TEXT DEFAULT 'manual',
    business_hours TEXT DEFAULT '',
    image_path TEXT DEFAULT '',
    menu_image_path TEXT DEFAULT '',
    last_contacted TEXT DEFAULT '',
    next_followup TEXT DEFAULT '',
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (business_id) REFERENCES businesses(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_businesses_area ON businesses(area);
CREATE INDEX IF NOT EXISTS idx_businesses_category ON businesses(category);
CREATE INDEX IF NOT EXISTS idx_businesses_status ON businesses(status);
CREATE INDEX IF NOT EXISTS idx_businesses_has_website ON businesses(has_website);
CREATE INDEX IF NOT EXISTS idx_businesses_priority ON businesses(priority);
CREATE INDEX IF NOT EXISTS idx_businesses_category_group ON businesses(category_group);
CREATE INDEX IF NOT EXISTS idx_notes_business_id ON notes(business_id);
"""

NEW_COLUMNS = [
    ("category_group", "TEXT DEFAULT ''"),
    ("priority", "TEXT DEFAULT 'warm'"),
    ("lead_score", "INTEGER DEFAULT 0"),
    ("whatsapp", "TEXT DEFAULT ''"),
    ("business_hours", "TEXT DEFAULT ''"),
    ("image_path", "TEXT DEFAULT ''"),
    ("menu_image_path", "TEXT DEFAULT ''"),
    ("last_contacted", "TEXT DEFAULT ''"),
    ("next_followup", "TEXT DEFAULT ''"),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def migrate_db():
    conn = get_db()
    for col_name, col_type in NEW_COLUMNS:
        try:
            conn.execute(f"ALTER TABLE businesses ADD COLUMN {col_name} {col_type}")
        except sqlite3.OperationalError:
            pass  # column already exists
    conn.commit()
    conn.close()


def init_db():
    conn = get_db()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()
    migrate_db()


def query(sql, params=()):
    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return rows


def query_one(sql, params=()):
    conn = get_db()
    row = conn.execute(sql, params).fetchone()
    conn.close()
    return row


def execute(sql, params=()):
    conn = get_db()
    cursor = conn.execute(sql, params)
    conn.commit()
    lastrowid = cursor.lastrowid
    conn.close()
    return lastrowid


def compute_lead_score(biz):
    score = 0
    if not biz.has_website:
        score += 30
    if biz.google_rating and biz.google_rating >= 4.0:
        score += 25
    if biz.phone:
        score += 20
    if biz.status == "new":
        score += 15
    # Combo bonus: no website + good rating + has phone
    if not biz.has_website and biz.phone and biz.google_rating and biz.google_rating >= 4.0:
        score += 10
    return score


def insert_business(biz):
    return execute(
        """INSERT OR IGNORE INTO businesses
           (name, category, category_group, address, area, phone, whatsapp,
            has_website, website_url, google_maps_url, google_place_id,
            google_rating, status, priority, lead_score, source,
            business_hours, image_path, menu_image_path,
            last_contacted, next_followup)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (biz.name, biz.category, biz.category_group, biz.address, biz.area,
         biz.phone, biz.whatsapp, int(biz.has_website), biz.website_url,
         biz.google_maps_url, biz.google_place_id, biz.google_rating,
         biz.status, biz.priority, biz.lead_score, biz.source,
         biz.business_hours, biz.image_path, biz.menu_image_path,
         biz.last_contacted, biz.next_followup),
    )


def insert_note(business_id, content):
    return execute(
        "INSERT INTO notes (business_id, content) VALUES (?, ?)",
        (business_id, content),
    )


def get_business(business_id):
    return query_one("SELECT * FROM businesses WHERE id = ?", (business_id,))


def get_notes(business_id):
    return query(
        "SELECT * FROM notes WHERE business_id = ? ORDER BY created_at DESC",
        (business_id,),
    )


def update_status(business_id, status):
    extra = ""
    params = [status]
    if status == "contacted":
        extra = ", last_contacted = datetime('now')"
    params.append(business_id)
    execute(
        f"UPDATE businesses SET status = ?, updated_at = datetime('now'){extra} WHERE id = ?",
        params,
    )


def update_priority(business_id, priority):
    execute(
        "UPDATE businesses SET priority = ?, updated_at = datetime('now') WHERE id = ?",
        (priority, business_id),
    )


def update_followup(business_id, next_followup):
    execute(
        "UPDATE businesses SET next_followup = ?, updated_at = datetime('now') WHERE id = ?",
        (next_followup, business_id),
    )


def update_image(business_id, field, path):
    if field not in ("image_path", "menu_image_path"):
        return
    execute(
        f"UPDATE businesses SET {field} = ?, updated_at = datetime('now') WHERE id = ?",
        (path, business_id),
    )


def search_businesses(q="", category="", area="", status="", has_website=None,
                       category_group="", priority="", page=1, per_page=25):
    conditions = []
    params = []

    if q:
        conditions.append("(name LIKE ? OR address LIKE ? OR phone LIKE ?)")
        params.extend([f"%{q}%"] * 3)
    if category:
        conditions.append("category = ?")
        params.append(category)
    if area:
        conditions.append("area = ?")
        params.append(area)
    if status:
        conditions.append("status = ?")
        params.append(status)
    if has_website is not None:
        conditions.append("has_website = ?")
        params.append(int(has_website))
    if category_group:
        conditions.append("category_group = ?")
        params.append(category_group)
    if priority:
        conditions.append("priority = ?")
        params.append(priority)

    where = "WHERE " + " AND ".join(conditions) if conditions else ""

    count_row = query_one(f"SELECT COUNT(*) as cnt FROM businesses {where}", params)
    total = count_row["cnt"]

    offset = (page - 1) * per_page
    rows = query(
        f"SELECT * FROM businesses {where} ORDER BY lead_score DESC, created_at DESC LIMIT ? OFFSET ?",
        params + [per_page, offset],
    )
    return rows, total


def get_hot_leads(limit=5):
    return query(
        "SELECT * FROM businesses ORDER BY lead_score DESC LIMIT ?",
        (limit,),
    )


def get_upcoming_followups(limit=5):
    return query(
        """SELECT * FROM businesses
           WHERE next_followup != '' AND next_followup IS NOT NULL
           ORDER BY next_followup ASC LIMIT ?""",
        (limit,),
    )


def get_stats():
    total = query_one("SELECT COUNT(*) as cnt FROM businesses")["cnt"]
    no_website = query_one(
        "SELECT COUNT(*) as cnt FROM businesses WHERE has_website = 0"
    )["cnt"]

    status_rows = query(
        "SELECT status, COUNT(*) as cnt FROM businesses GROUP BY status"
    )
    status_counts = {r["status"]: r["cnt"] for r in status_rows}

    category_rows = query(
        "SELECT category, COUNT(*) as cnt FROM businesses GROUP BY category ORDER BY cnt DESC"
    )
    category_counts = {r["category"]: r["cnt"] for r in category_rows}

    area_rows = query(
        "SELECT area, COUNT(*) as cnt FROM businesses GROUP BY area ORDER BY cnt DESC"
    )
    area_counts = {r["area"]: r["cnt"] for r in area_rows}

    # Grouped category counts
    group_rows = query(
        "SELECT category_group, COUNT(*) as cnt FROM businesses GROUP BY category_group ORDER BY cnt DESC"
    )
    group_counts = {r["category_group"]: r["cnt"] for r in group_rows}

    # Priority counts
    priority_rows = query(
        "SELECT priority, COUNT(*) as cnt FROM businesses GROUP BY priority"
    )
    priority_counts = {r["priority"]: r["cnt"] for r in priority_rows}

    return {
        "total": total,
        "no_website": no_website,
        "status": status_counts,
        "categories": category_counts,
        "areas": area_counts,
        "groups": group_counts,
        "priorities": priority_counts,
    }
