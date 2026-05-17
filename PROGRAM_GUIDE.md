# Elite Social Media — Complete Program Guide
> Everything you need to know for your project discussion.

---

## 1. Project Overview

**Elite Social Media** is a desktop social media application built with:
- **Python** — the programming language
- **tkinter** — Python's built-in GUI library (creates windows, buttons, forms)
- **Neo4j** — a graph database that stores all data (users, friendships, messages)
- **py2neo** — a Python library that lets us talk to Neo4j using Python code

The app lets users register, add friends, chat, search for people by interest, and see profile statistics.

---

## 2. MVC Architecture (Most Important Concept)

The project is structured using the **MVC (Model-View-Controller)** design pattern. This separates the code into 3 layers so each part has one clear responsibility.

```
┌─────────────────────────────────────────────────────────┐
│                        USER                             │
│                    clicks buttons                       │
└──────────────────────────┬──────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │    VIEW     │  ← What the user SEES
                    │  (tkinter)  │    login_view.py
                    │             │    register_view.py
                    │             │    home_view.py ... etc
                    └──────┬──────┘
                           │ calls
                    ┌──────▼──────┐
                    │ CONTROLLER  │  ← The BRAIN — decides what to do
                    │             │    auth_controller.py
                    │             │    friend_controller.py
                    │             │    chat_controller.py
                    │             │    profile_controller.py
                    └──────┬──────┘
                           │ calls
                    ┌──────▼──────┐
                    │    MODEL    │  ← Talks to the DATABASE
                    │  (py2neo)   │    user_model.py
                    │             │    friend_model.py
                    │             │    message_model.py
                    └──────┬──────┘
                           │ Cypher queries
                    ┌──────▼──────┐
                    │   Neo4j     │  ← Stores all DATA
                    │  Database   │
                    └─────────────┘
```

### Why MVC?
- **Separation of concerns** — if the UI changes, you don't touch the database code
- **Easier to debug** — you know exactly which layer has the problem
- **Easier to maintain** — each file has one clear job

---

## 3. File Structure

```
PythonProject/
│
├── main.py                  ← Entry point. Creates the window, manages navigation
│
├── database/
│   ├── __init__.py
│   └── connection.py        ← Singleton Neo4j connection (connects once, reuses)
│
├── models/                  ← MODEL layer — all database queries live here
│   ├── __init__.py
│   ├── user_model.py        ← CRUD operations for User nodes
│   ├── friend_model.py      ← Friend requests, relationships, recommendations
│   └── message_model.py     ← Sending and reading chat messages
│
├── controllers/             ← CONTROLLER layer — business logic and validation
│   ├── __init__.py
│   ├── auth_controller.py   ← Login and registration logic
│   ├── profile_controller.py← Profile update and search logic
│   ├── friend_controller.py ← Friend request workflow logic
│   └── chat_controller.py   ← Chat logic
│
└── views/                   ← VIEW layer — all UI screens
    ├── __init__.py
    ├── constants.py         ← Colors and fonts used across all screens
    ├── login_view.py        ← Login screen
    ├── register_view.py     ← Registration screen
    ├── home_view.py         ← Main screen with sidebar navigation
    ├── profile_view.py      ← View/edit your profile
    ├── friends_view.py      ← Friends list + send/accept friend requests
    ├── chat_view.py         ← Real-time chat window (popup)
    ├── search_view.py       ← Search users by interest or hobby
    ├── recommendations_view.py ← People You May Know feature
    └── stats_view.py        ← Profile statistics dashboard
```

---

## 4. Neo4j Graph Database — How the Data is Stored

### Why a Graph Database?
Social networks are naturally a graph:
- People = **Nodes**
- Friendships = **Edges (Relationships)**

Neo4j is perfect for queries like "find friends of my friends" which are very slow in regular databases (SQL) but instant in graph databases.

### The Graph Schema

```
         ┌─────────────────────────┐
         │       User Node         │
         │─────────────────────────│
         │ username   (unique)     │
         │ password               │
         │ age                    │
         │ hobbies    (list)      │
         │ interests  (list)      │
         │ ip_address             │
         │ photo_path             │
         │ created_at             │
         └─────────────────────────┘
```

### Relationship Types

```
(Ali) ──[:FRIEND_REQUEST]──────────► (Sara)   ← pending, waiting for accept
(Ali) ──[:FRIEND {since: "..."}]───► (Sara)   ← accepted as Friend
(Ali) ──[:BROTHER {since: "..."}]──► (Omar)   ← accepted as Brother
(Ali) ──[:COWORKER {since: "..."}]─► (Khalid) ← accepted as Coworker
(Ali) ──[:SENT_MESSAGE {content, timestamp}]─► (Sara) ← a chat message
```

### Cypher Query Language
Neo4j uses **Cypher** — a query language designed for graphs.

| Cypher | Meaning |
|--------|---------|
| `MATCH (n:User)` | Find nodes with label "User" |
| `CREATE (n:User {name: "Ali"})` | Create a new User node |
| `MATCH (a)-[r]->(b)` | Find a relationship from a to b |
| `WHERE "AI" IN n.interests` | Filter: AI must be in the interests list |
| `RETURN n` | Return the result |
| `MERGE` | Create only if it doesn't already exist |
| `DELETE r` | Delete a relationship |
| `SET n.age = "23"` | Update a property |

---

## 5. The Seven Features — How Each One Works

### Feature 1: Create Account
**Files:** `register_view.py` → `auth_controller.py` → `user_model.py`

1. User fills in the form (username, password, age, hobbies, interests, photo)
2. Controller checks: username not empty, not already taken
3. Model creates a **Neo4j User node** with all properties
4. The user's **IP address** is automatically captured using `socket.gethostbyname()`

**Cypher used:**
```cypher
CREATE (:User {
  username: "ali",
  password: "pass123",
  age: "22",
  hobbies: ["gaming", "hiking"],
  interests: ["tech", "AI"],
  ip_address: "127.0.0.1",
  created_at: "2026-05-17 ..."
})
```

---

### Feature 2: Update Profile Attributes
**Files:** `profile_view.py` → `profile_controller.py` → `user_model.py`

1. Profile screen loads current values from Neo4j
2. User edits age, hobbies (comma-separated), interests, or photo
3. Model pushes the updated node back to Neo4j using `graph.push(node)`

**Cypher used (by py2neo internally):**
```cypher
MATCH (u:User {username: "ali"})
SET u.age = "23", u.hobbies = ["gaming","hiking","cooking"]
```

---

### Feature 3: Search People by Interest
**Files:** `search_view.py` → `profile_controller.py` → `user_model.py`

1. User types an interest (e.g., "AI") and clicks Search
2. Model runs a Cypher query checking BOTH interests AND hobbies lists
3. Results are displayed as cards with an "Add Friend" button

**Cypher used:**
```cypher
MATCH (u:User)
WHERE $val IN u.interests OR $val IN u.hobbies
RETURN u
```
The `$val` is a **parameter** (prevents injection attacks — safe practice).

---

### Feature 4: Friend Requests with Relationship Types
**Files:** `friends_view.py` → `friend_controller.py` → `friend_model.py`

**Sending a request:**
1. User types a username and clicks "Send Request"
2. Model checks: not already requested, not already friends
3. Creates a `:FRIEND_REQUEST` relationship

**Accepting a request:**
1. Pending requests tab shows who sent requests
2. User clicks Accept → a dialog asks: Friend / Brother / Coworker?
3. Model **deletes** the `:FRIEND_REQUEST` relationship
4. Model **creates** the actual relationship (`:FRIEND`, `:BROTHER`, or `:COWORKER`) with a `since` timestamp

**Rejecting:** Just deletes the `:FRIEND_REQUEST` relationship.

**Cypher for sending:**
```cypher
MATCH (a:User {username:"ali"}), (b:User {username:"sara"})
CREATE (a)-[:FRIEND_REQUEST {timestamp: "2026-05-17"}]->(b)
```

**Cypher for accepting (e.g., as FRIEND):**
```cypher
-- Step 1: Delete the pending request
MATCH (a:User {username:"ali"})-[r:FRIEND_REQUEST]->(b:User {username:"sara"})
DELETE r

-- Step 2: Create the real relationship
MATCH (a:User {username:"ali"}), (b:User {username:"sara"})
CREATE (a)-[:FRIEND {since: "2026-05-17"}]->(b)
```

**Getting friends list:**
```cypher
MATCH (u:User {username:"ali"})-[r]-(friend:User)
WHERE type(r) IN ['FRIEND','BROTHER','COWORKER']
RETURN DISTINCT friend, type(r) AS rel_type
```
Note the undirected `-[r]-` — this matches the relationship regardless of which direction it was created.

---

### Feature 5: Chat with Message Logging + IP Storage
**Files:** `friends_view.py` → opens `chat_view.py` → `chat_controller.py` → `message_model.py`

1. From the friends list, user clicks "Chat" next to a friend
2. A **popup window** opens showing conversation history
3. Messages are stored as **`:SENT_MESSAGE` relationships** (not as nodes) — the relationship itself holds the content and timestamp
4. The chat window **auto-refreshes every 3 seconds** using `self.after(3000, self._poll)`
5. IP address is stored on the User node at registration time

**Cypher for sending:**
```cypher
MATCH (a:User {username:"ali"}), (b:User {username:"sara"})
CREATE (a)-[:SENT_MESSAGE {content:"Hello!", timestamp:"2026-05-17 14:00"}]->(b)
```

**Cypher for reading conversation:**
```cypher
MATCH (a:User {username:"ali"})-[m:SENT_MESSAGE]-(b:User {username:"sara"})
RETURN startNode(m).username AS sender, m.content AS content, m.timestamp AS ts
ORDER BY m.timestamp
```
The `startNode(m)` tells us who sent the message (the node the arrow starts from).

---

### Feature 6: Friend Recommendations (People You May Know)
**Files:** `recommendations_view.py` → `friend_controller.py` → `friend_model.py`

This is the **custom feature**. It implements a **Friends-of-Friends** algorithm:
- Find all your friends
- Find their friends (mutual connections)
- Exclude people you're already connected to
- Sort by how many mutual friends you share

**Cypher used:**
```cypher
MATCH (u:User {username:"ali"})-[r1]-(mutual:User)-[r2]-(suggested:User)
WHERE type(r1) IN ['FRIEND','BROTHER','COWORKER']
  AND type(r2) IN ['FRIEND','BROTHER','COWORKER']
  AND NOT (u)-[]-(suggested)          -- not already connected
  AND suggested.username <> "ali"     -- not yourself
RETURN DISTINCT suggested, COUNT(mutual) AS mutual_count
ORDER BY mutual_count DESC
LIMIT 5
```

**Why this is good for a graph database:** This kind of 2-hop traversal (`u → mutual → suggested`) would require 2 JOIN operations in SQL, but in Neo4j it's a single natural pattern match.

---

### Feature 7: Profile Statistics
**Files:** `stats_view.py` → `friend_model.py` + `message_model.py` + `profile_controller.py`

Displays a dashboard of stats for the logged-in user:

| Stat | How it's calculated |
|------|---------------------|
| Total Friends | `COUNT(DISTINCT friend)` where relationship is FRIEND/BROTHER/COWORKER |
| Messages Sent | `COUNT(m)` on outgoing SENT_MESSAGE relationships |
| Messages Received | `COUNT(m)` on incoming SENT_MESSAGE relationships |
| Hobbies count | `len(user["hobbies"])` from the node property |
| Interests count | `len(user["interests"])` from the node property |
| Account Age | `created_at` property stored at registration |
| Relationship Breakdown | GROUP BY relationship type with COUNT |
| IP Address | `ip_address` property stored at registration |

**Cypher for relationship breakdown:**
```cypher
MATCH (u:User {username:"ali"})-[r]-(friend:User)
WHERE type(r) IN ['FRIEND','BROTHER','COWORKER']
RETURN type(r) AS rel_type, COUNT(DISTINCT friend) AS count
```

---

## 6. Database Connection — Singleton Pattern

**File:** `database/connection.py`

```python
class DB:
    _instance = None   # stored once, reused forever

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))
        return cls._instance
```

**Why Singleton?** Creating a database connection is expensive (takes time). The Singleton pattern ensures we connect **once** and reuse that same connection throughout the entire application. Every model calls `DB.get()` and gets the same connection object.

**bolt://localhost:7687** — the Bolt protocol is Neo4j's efficient binary connection protocol. Port 7687 is the default.

---

## 7. Security Considerations

| Risk | How we handle it |
|------|-----------------|
| Cypher injection | We use **parameterized queries** (`$val`, `$u`, `$f`, `$t`) instead of string concatenation |
| Relationship type injection | `ALLOWED_REL_TYPES = {"FRIEND", "BROTHER", "COWORKER"}` — whitelist validation |
| Duplicate friend requests | Checked before creating a new request |

**Example of safe parameterized query:**
```python
# SAFE — parameter is passed separately, Neo4j handles escaping
graph.run("MATCH (u:User {username:$u}) RETURN u", u=username)

# UNSAFE (we never do this) — string concatenation allows injection
graph.run(f"MATCH (u:User {{username:'{username}'}}) RETURN u")
```

---

## 8. Navigation Flow

```
App starts
    │
    ▼
Login Screen
    ├── [Login] → validates credentials in Neo4j → Home Screen
    └── [Register] → Register Screen → back to Login

Home Screen (sidebar navigation)
    ├── Profile      → view & edit your attributes
    ├── Friends      → My Friends tab + Pending Requests tab
    │                   └── [Chat] → Chat Popup Window
    ├── Search People → search by interest/hobby, add friend from results
    ├── Recommendations → friends-of-friends suggestions
    └── Statistics   → your profile dashboard
```

---

## 9. Key Python Concepts Used

| Concept | Where used |
|---------|-----------|
| **Classes** | Every view is a `tk.Frame` subclass; `DB` uses a class with class methods |
| **Inheritance** | `LoginView(tk.Frame)`, `ChatView(tk.Toplevel)` inherit from tkinter widgets |
| **Singleton pattern** | `DB` class — one connection for the whole app |
| **Lambda functions** | Button commands: `command=lambda n=name: self._open_chat(n)` |
| **List comprehensions** | `[h.strip() for h in hobbies_str.split(",") if h.strip()]` |
| **Exception handling** | `try/except` around DB connection and photo loading |
| **f-strings** | `f"Chat with {friend_username}"` — string formatting |
| **`*args, **kwargs`** | `_swap(self, frame_class, **kwargs)` — flexible argument passing |

---

## 10. How to Run the App

### Prerequisites
1. **Neo4j Desktop** must be installed and the **PythonProject** DBMS must be **RUNNING** (green dot)
2. Python 3.11 (Homebrew) with py2neo installed

### Run command
```bash
cd ~/Documents/PythonProject
python3.11 main.py
```

### Connection settings (database/connection.py)
```python
Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))
#      ↑ protocol + host + port    ↑ username  ↑ password
```

---

## 11. Common Questions & Answers

**Q: Why Neo4j instead of MySQL?**
A: Social networks are graphs by nature. Finding friends-of-friends in SQL requires expensive JOIN operations across multiple tables. In Neo4j, it's a single pattern match traversal — much faster and more natural.

**Q: What is Cypher?**
A: Cypher is Neo4j's query language. It uses ASCII art-like syntax to represent graph patterns: `(node)-[:RELATIONSHIP]->(node)`.

**Q: What does py2neo do?**
A: py2neo is a Python library (installed via `pip install py2neo`) that lets Python code send Cypher queries to Neo4j and get results back as Python objects.

**Q: What is tkinter?**
A: tkinter is Python's standard GUI library. It creates native desktop windows, buttons, text fields, etc. It's included with Python — no extra installation needed.

**Q: Why is the relationship type validated against a whitelist?**
A: To prevent **Cypher injection**. If a user types `:HACKED]-(n)//` as the relationship type, it could break the query. We only allow `FRIEND`, `BROTHER`, or `COWORKER`.

**Q: How are messages stored — as nodes or relationships?**
A: As **relationships** (`:SENT_MESSAGE`). The relationship itself has `content` and `timestamp` properties. This is efficient because finding all messages between two people is just one pattern match on their direct relationship.

**Q: How does the chat refresh work?**
A: `self.after(3000, self._poll)` — tkinter's `after()` method schedules a function to run after 3000 milliseconds. It reloads the conversation from Neo4j, then schedules itself again, creating a polling loop.

**Q: What is the Singleton pattern?**
A: A design pattern that ensures a class has only **one instance**. Our `DB` class checks `if cls._instance is None` before creating a new connection. After the first call, every subsequent `DB.get()` returns the same connection object.

**Q: What is the IP address used for?**
A: The IP address is captured using `socket.gethostbyname(socket.gethostname())` at registration time and stored as a property on the User node. It's displayed in the Statistics screen.
