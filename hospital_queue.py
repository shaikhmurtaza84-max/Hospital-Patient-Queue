"""Hospital Patient Queue Management System (Data Structures & Algorithms project)

All data structures are built from scratch (no heapq, deque or sorted()).
Data is saved to hospital_data.json after every change.
"""
import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hospital_data.json")


# ---------- 1. Linked list (used by queue, stack, history, hash chains) ----------
class Node:
    def __init__(self, data, nxt=None):
        self.data, self.next = data, nxt


class LinkedList:
    def __init__(self):
        self.head = self.tail = None
        self.size = 0

    def push_front(self, data):                      # O(1)
        self.head = Node(data, self.head)
        if self.tail is None:
            self.tail = self.head
        self.size += 1

    def push_back(self, data):                       # O(1)
        node = Node(data)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def pop_front(self):                             # O(1)
        if self.head is None:
            return None
        data = self.head.data
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return data

    def remove(self, match):                         # O(n)
        prev, cur = None, self.head
        while cur:
            if match(cur.data):
                if prev:
                    prev.next = cur.next
                else:
                    self.head = cur.next
                if cur is self.tail:
                    self.tail = prev
                self.size -= 1
                return cur.data
            prev, cur = cur, cur.next
        return None

    def __iter__(self):
        cur = self.head
        while cur:
            yield cur.data
            cur = cur.next


# ---------- 2. Stack (undo) and Queue (normal OPD patients) ----------
class Stack(LinkedList):
    def push(self, x): self.push_front(x)            # LIFO
    def pop(self): return self.pop_front()


class Queue(LinkedList):
    def enqueue(self, x): self.push_back(x)          # FIFO
    def dequeue(self): return self.pop_front()


# ---------- 3. Min-heap priority queue (emergency patients) ----------
class MinHeap:
    """Array-based. Lower severity first; ties go to the earlier arrival."""

    def __init__(self, key):
        self.a, self.key = [], key

    def push(self, item):                            # O(log n)
        self.a.append(item)
        self._up(len(self.a) - 1)

    def pop(self):                                   # O(log n)
        return self.remove_at(0) if self.a else None

    def remove_at(self, i):
        item, last = self.a[i], self.a.pop()
        if i < len(self.a):
            self.a[i] = last
            self._up(i)
            self._down(i)
        return item

    def _up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self.key(self.a[i]) >= self.key(self.a[parent]):
                break
            self.a[i], self.a[parent] = self.a[parent], self.a[i]
            i = parent

    def _down(self, i):
        n = len(self.a)
        while True:
            best = i
            for c in (2 * i + 1, 2 * i + 2):
                if c < n and self.key(self.a[c]) < self.key(self.a[best]):
                    best = c
            if best == i:
                return
            self.a[i], self.a[best] = self.a[best], self.a[i]
            i = best


# ---------- 4. Hash table with chaining (patient records) ----------
class HashTable:
    def __init__(self, capacity=31):
        self.buckets = [LinkedList() for _ in range(capacity)]

    def _bucket(self, key):
        h = 0
        for ch in str(key):
            h = (h * 31 + ord(ch)) % len(self.buckets)
        return self.buckets[h]

    def put(self, key, value):                       # O(1) average
        for pair in self._bucket(key):
            if pair[0] == key:
                pair[1] = value
                return
        self._bucket(key).push_back([key, value])

    def get(self, key):                              # O(1) average
        for k, v in self._bucket(key):
            if k == key:
                return v
        return None

    def delete(self, key):
        self._bucket(key).remove(lambda pair: pair[0] == key)


# ---------- 5. AVL tree (alphabetical patient index) ----------
class TreeNode:
    def __init__(self, key, value):
        self.key, self.value = key, value
        self.left = self.right = None
        self.height = 1


def height(n):
    return n.height if n else 0


def update(n):
    n.height = 1 + max(height(n.left), height(n.right))


def rotate_right(y):
    x = y.left
    y.left, x.right = x.right, y
    update(y)
    update(x)
    return x


def rotate_left(x):
    y = x.right
    x.right, y.left = y.left, x
    update(x)
    update(y)
    return y


def balance(n):
    update(n)
    diff = height(n.left) - height(n.right)
    if diff > 1:
        if height(n.left.left) < height(n.left.right):
            n.left = rotate_left(n.left)
        return rotate_right(n)
    if diff < -1:
        if height(n.right.right) < height(n.right.left):
            n.right = rotate_right(n.right)
        return rotate_left(n)
    return n


def avl_insert(root, key, value):                    # O(log n)
    if root is None:
        return TreeNode(key, value)
    if key < root.key:
        root.left = avl_insert(root.left, key, value)
    else:
        root.right = avl_insert(root.right, key, value)
    return balance(root)


def avl_delete(root, key):                           # O(log n)
    if root is None:
        return None
    if key < root.key:
        root.left = avl_delete(root.left, key)
    elif key > root.key:
        root.right = avl_delete(root.right, key)
    else:
        if not root.left:
            return root.right
        if not root.right:
            return root.left
        successor = root.right
        while successor.left:
            successor = successor.left
        root.key, root.value = successor.key, successor.value
        root.right = avl_delete(root.right, successor.key)
    return balance(root)


def inorder(root):                                   # recursive traversal
    if root:
        yield from inorder(root.left)
        yield root.value
        yield from inorder(root.right)


# ---------- 6. Sorting and searching ----------
def merge_sort(items, key):                          # O(n log n)
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left, right = merge_sort(items[:mid], key), merge_sort(items[mid:], key)
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    return result + left[i:] + right[j:]


def lower_bound(items, target, key):                 # binary search, O(log n)
    lo, hi = 0, len(items)
    while lo < hi:
        mid = (lo + hi) // 2
        if key(items[mid]) < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


# ---------- 7. Graph (hospital map) with Dijkstra ----------
class Graph:
    def __init__(self):
        self.places = []
        self.adj = HashTable()

    def add_edge(self, u, v, metres):
        for a, b in ((u, v), (v, u)):
            if self.adj.get(a) is None:
                self.adj.put(a, LinkedList())
                self.places.append(a)
            self.adj.get(a).push_back((b, metres))

    def shortest_path(self, start, end):             # O((V+E) log V)
        dist, parent = HashTable(), HashTable()
        dist.put(start, 0)
        heap = MinHeap(key=lambda x: x[0])
        heap.push((0, start))
        while heap.a:
            d, u = heap.pop()
            if u == end:
                break
            if d > dist.get(u):
                continue
            for v, w in self.adj.get(u):
                if dist.get(v) is None or d + w < dist.get(v):
                    dist.put(v, d + w)
                    parent.put(v, u)
                    heap.push((d + w, v))
        path, node = Stack(), end                    # stack reverses the path
        while node is not None:
            path.push(node)
            node = parent.get(node)
        return list(path), dist.get(end)


# ---------- The hospital system ----------
LEVELS = {1: "Critical", 2: "Serious", 3: "Normal"}
DEPARTMENTS = {1: "ICU", 2: "Emergency", 3: "OPD"}


class Patient:
    def __init__(self, pid, name, age, severity, problem):
        self.pid, self.name, self.age = pid, name, age
        self.severity, self.problem = severity, problem
        self.token = 0
        self.waiting = False
        self.history = LinkedList()                  # completed visits

    def __str__(self):
        status = "waiting" if self.waiting else "treated"
        return (f"#{self.pid:<4} {self.name:<18} age {self.age:<4} "
                f"{LEVELS[self.severity]:<9} {status:<8} {self.problem}")


class Hospital:
    def __init__(self):
        self.records = HashTable()
        self.name_index = None                       # AVL root
        self.emergency = MinHeap(key=lambda p: (p.severity, p.token))
        self.opd = Queue()
        self.undo_stack = Stack()
        self.next_id, self.next_token = 1, 1
        self.map = Graph()
        for u, v, d in (("Reception", "OPD", 20), ("Reception", "Emergency", 15),
                        ("Emergency", "ICU", 30), ("OPD", "Lab", 25),
                        ("Lab", "ICU", 20), ("OPD", "Pharmacy", 10),
                        ("Emergency", "Lab", 50)):
            self.map.add_edge(u, v, d)

    def _join_line(self, p):
        p.token, p.waiting = self.next_token, True
        self.next_token += 1
        if p.severity < 3:
            self.emergency.push(p)
        else:
            self.opd.enqueue(p)

    def _leave_line(self, p):
        if p.severity < 3:
            self.emergency.remove_at(self.emergency.a.index(p))
        else:
            self.opd.remove(lambda x: x is p)
        p.waiting = False

    def register(self, name, age, severity, problem):
        p = Patient(self.next_id, name, age, severity, problem)
        self.next_id += 1
        self.records.put(p.pid, p)
        self.name_index = avl_insert(self.name_index, (name.lower(), p.pid), p)
        self._join_line(p)
        self.undo_stack.push(("register", p, None))
        return p

    def revisit(self, pid, severity, problem):
        p = self.records.get(pid)
        if p is None or p.waiting:
            return None
        old = (p.severity, p.problem)
        p.severity, p.problem = severity, problem
        self._join_line(p)
        self.undo_stack.push(("revisit", p, old))
        return p

    def serve(self):
        p = self.emergency.pop() or self.opd.dequeue()
        if p:
            p.waiting = False
            p.history.push_front(f"{LEVELS[p.severity]}: {p.problem}")
            self.undo_stack.push(("serve", p, None))
        return p

    def undo(self):
        action = self.undo_stack.pop()
        if action is None:
            return "Nothing to undo."
        kind, p, old = action
        if kind == "serve":
            p.history.pop_front()
            p.waiting = True
            if p.severity < 3:
                self.emergency.push(p)               # original token keeps its place
            else:
                self.opd.push_front(p)
        else:
            self._leave_line(p)
            if kind == "register":
                self.records.delete(p.pid)
                self.name_index = avl_delete(self.name_index, (p.name.lower(), p.pid))
            else:
                p.severity, p.problem = old
        return f"Undid '{kind}' for {p.name}."

    def waiting_list(self):
        emergencies = merge_sort(self.emergency.a, self.emergency.key)
        return emergencies + list(self.opd)

    def all_patients(self):
        return list(inorder(self.name_index))        # already alphabetical

    def patients_aged_at_least(self, age):
        by_age = merge_sort(self.all_patients(), key=lambda p: p.age)
        return by_age[lower_bound(by_age, age, key=lambda p: p.age):]


# ---------- File handling ----------
def save(h, path=DATA_FILE):
    patients = [{"pid": p.pid, "name": p.name, "age": p.age, "severity": p.severity,
                 "problem": p.problem, "token": p.token, "waiting": p.waiting,
                 "history": list(p.history)} for p in h.all_patients()]
    # Undo actions are stored by patient ID, top of stack first
    undo = [[kind, p.pid, old] for kind, p, old in h.undo_stack]
    data = {"next_id": h.next_id, "next_token": h.next_token,
            "patients": patients, "undo": undo}
    # Write a temporary file first, so a crash cannot leave half-written data
    with open(path + ".tmp", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    os.replace(path + ".tmp", path)


def load(path=DATA_FILE):
    h = Hospital()
    if not os.path.exists(path):                     # first run
        return h
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    h.next_id, h.next_token = data["next_id"], data["next_token"]
    waiting = []
    for d in data["patients"]:                       # rebuild hash table and AVL tree
        p = Patient(d["pid"], d["name"], d["age"], d["severity"], d["problem"])
        p.token, p.waiting = d["token"], d["waiting"]
        for visit in d["history"]:
            p.history.push_back(visit)
        h.records.put(p.pid, p)
        h.name_index = avl_insert(h.name_index, (p.name.lower(), p.pid), p)
        if p.waiting:
            waiting.append(p)
    for p in merge_sort(waiting, key=lambda p: p.token):   # rebuild heap and queue
        if p.severity < 3:
            h.emergency.push(p)
        else:
            h.opd.enqueue(p)
    for kind, pid, old in data["undo"]:              # rebuild stack, same order
        h.undo_stack.push_back((kind, h.records.get(pid), old))
    return h


# ---------- Menu ----------
def ask_int(prompt, low=0, high=10**6):
    while True:
        try:
            value = int(input(prompt))
            if low <= value <= high:
                return value
        except ValueError:
            pass
        print(f"  Enter a number from {low} to {high}.")


def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  This cannot be empty.")


def show(patients):
    if not patients:
        print("  No patients found.")
    for p in patients:
        print(" ", p)


MENU = """
===== HOSPITAL QUEUE SYSTEM =====
 1. Register new patient      6. Search by name
 2. Treat next patient        7. All patients (A-Z)
 3. View waiting list         8. Patients above an age
 4. Returning patient         9. Directions to a department
 5. Patient record by ID     10. Undo last action
                              0. Exit"""


def main():
    try:
        h = load()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Could not read {DATA_FILE}: {error}")
        print("Fix or rename the file, then run again. It has not been changed.")
        return
    while True:
        print(MENU)
        choice = ask_int("Choice: ", 0, 10)
        if choice == 0:
            break
        elif choice == 1:
            p = h.register(ask_text("Name: "), ask_int("Age: ", 0, 120),
                           ask_int("Severity (1 critical, 2 serious, 3 normal): ", 1, 3),
                           ask_text("Problem: "))
            print(f"Registered. ID {p.pid}, token {p.token}, go to {DEPARTMENTS[p.severity]}.")
        elif choice == 2:
            p = h.serve()
            print(f"Now treating: {p.name} (ID {p.pid})" if p else "No one is waiting.")
        elif choice == 3:
            show(h.waiting_list())
        elif choice == 4:
            p = h.revisit(ask_int("Patient ID: "), ask_int("Severity (1-3): ", 1, 3),
                          ask_text("Problem: "))
            print("Added to queue." if p else "ID not found, or already waiting.")
        elif choice == 5:
            p = h.records.get(ask_int("Patient ID: "))
            show([p] if p else [])
            if p:
                for visit in p.history:
                    print("    past visit ->", visit)
        elif choice == 6:
            text = ask_text("Name starts with: ").lower()
            show([p for p in h.all_patients() if p.name.lower().startswith(text)])
        elif choice == 7:
            show(h.all_patients())
        elif choice == 8:
            show(h.patients_aged_at_least(ask_int("Minimum age: ", 0, 120)))
        elif choice == 9:
            for i, place in enumerate(h.map.places, 1):
                print(f"  {i}. {place}")
            n = ask_int("Destination number: ", 1, len(h.map.places))
            path, metres = h.map.shortest_path("Reception", h.map.places[n - 1])
            print(f"  {' -> '.join(path)}  ({metres} m)")
        else:
            print(h.undo())

        if choice in (1, 2, 4, 10):                  # options that change data
            try:
                save(h)
            except OSError as error:
                print(f"  Warning: could not save data ({error}).")


if __name__ == "__main__":
    main()
