"""Design-level diagrams: class, sequence, activity, ER, schema, state, CFG, Git workflow."""
import math

from diagram_lib import Diagram


def class_diagram():
    d = Diagram("06_class_diagram", "Figure 6: UML Class Diagram", 1360, 1080)
    d.class_box("category", 40, 60, 240, "Category",
                ["- category_id : int  {PK}", "- name : str  {unique}", "- description : str"],
                ["+ courses : List<Course>"])
    d.class_box("course", 360, 40, 330, "Course",
                ["- course_id : int  {PK}", "- course_code : str  {unique}", "- title : str", "- description : text",
                 "- instructor_name : str", "- category_id : int  {FK}", "- duration_weeks : int", "- fee : Decimal",
                 "- level : CourseLevel", "- max_seats : int", "- available_seats : int", "- start_date : date",
                 "- end_date : date", "- status : CourseStatus"],
                ["+ booked_seats() : int", "+ occupancy_percent() : int", "+ has_ended() : bool", "+ is_reservable() : bool"])
    d.class_box("reservation", 780, 40, 330, "Reservation",
                ["- reservation_id : int  {PK}", "- reservation_code : str  {unique}", "- student_id : int  {FK}",
                 "- course_id : int  {FK}", "- status : ReservationStatus", "- active_key : str  {unique, nullable}",
                 "- amount : Decimal", "- reserved_at : datetime", "- cancelled_at : datetime", "- admin_remarks : str"],
                ["+ is_active() : bool"])
    d.class_box("mixin", 470, 560, 300, "PasswordMixin", ["- password_hash : str"],
                ["+ set_password(raw : str) : void", "+ check_password(raw : str) : bool"],
                stereotype="abstract", abstract=True, head="#f1f5f9")
    d.class_box("admin", 40, 520, 290, "Admin",
                ["- admin_id : int  {PK}", "- username : str  {unique}", "- full_name : str", "- email : str  {unique}",
                 "- created_at : datetime", "- last_login : datetime"], ["+ initials() : str"])
    d.class_box("student", 880, 500, 320, "Student",
                ["- student_id : int  {PK}", "- full_name : str", "- email : str  {unique}", "- phone : str",
                 "- is_active : bool", "- created_at : datetime", "- last_login : datetime"],
                ["+ initials() : str", "+ active_reservation_count() : int"])
    d.class_box("enum_level", 1180, 60, 160, "CourseLevel", ["Beginner", "Intermediate", "Advanced"], stereotype="enumeration", head="#fef3c7")
    d.class_box("enum_status", 1180, 220, 160, "ReservationStatus", ["Pending", "Confirmed", "Cancelled", "Rejected"], stereotype="enumeration", head="#fef3c7")
    d.class_box("enum_cstatus", 1180, 400, 160, "CourseStatus", ["Available", "Full", "Upcoming"], stereotype="enumeration", head="#fef3c7")

    d.class_box("auth_svc", 40, 830, 290, "AuthService",
                [], ["+ register_student(data) : Student", "+ authenticate_student(email, pwd) : Student",
                     "+ authenticate_admin(user, pwd) : Admin", "+ update_profile(student, data)",
                     "+ change_password(student, cur, new, conf)"], stereotype="service", head="#dcfce7")
    d.class_box("course_svc", 360, 830, 300, "CourseService",
                [], ["+ search_courses(q, category, level, duration)", "+ create_course(data) : Course",
                     "+ update_course(id, data) : Course", "+ delete_course(id) : void", "+ compute_status(course) : str"],
                stereotype="service", head="#dcfce7")
    d.class_box("res_svc", 690, 830, 320, "ReservationService",
                [], ["+ reserve_course(student_id, course_id) : Reservation", "+ cancel_reservation(res_id, student_id)",
                     "+ approve_reservation(res_id) : Reservation", "+ reject_reservation(res_id) : Reservation",
                     "+ generate_reservation_code() : str"], stereotype="service", head="#dcfce7")
    d.class_box("rep_svc", 1040, 830, 280, "ReportService",
                [], ["+ admin_statistics() : dict", "+ category_report() : list", "+ course_occupancy() : list",
                     "+ student_statistics(id) : dict"], stereotype="service", head="#dcfce7")

    d.edge("category", "course", "categorises", kind="aggregation", src_pt=(280, 150), tgt_pt=(360, 150),
           end_labels=[(0.05, "1"), (0.8, "0..*")], label_dy=-22)
    d.edge("course", "reservation", "has", kind="composition", src_pt=(690, 150), tgt_pt=(780, 150),
           end_labels=[(0.05, "1"), (0.75, "0..*")], label_dy=-22)
    d.edge("student", "reservation", "makes", kind="line", end_labels=[(0.15, "1"), (0.85, "0..*")], label_dx=30)
    d.edge("student", "mixin", kind="inherit")
    d.edge("admin", "mixin", kind="inherit")
    d.edge("reservation", "enum_status", "«type»", kind="dashed", label_dy=-10)
    d.edge("course_svc", "course", "«uses»", kind="dashed", points=[(400, 790), (400, 470)], label_pos=0.45, label_dx=-28, label_dy=0)
    d.edge("res_svc", "reservation", "«uses»", kind="dashed", points=[(840, 790), (840, 330)], label_pos=0.5, label_dx=-28, label_dy=0)
    d.edge("auth_svc", "admin", "«uses»", kind="dashed", label_dx=-30)
    d.edge("rep_svc", "student", "«uses»", kind="dashed", label_dx=30)
    d.add("enum_note", "note", 1180, 560, 160, 80, "Enumerations are the\ntypes of Course.level,\nCourse.status and\nReservation.status", size=10.5)
    return d


def sequence_reserve():
    d = Diagram("07_sequence_reserve", "Figure 7: UML Sequence Diagram - Reserve a Course Seat", 1280, 1020)
    lanes = [("l_student", "Student"), ("l_ui", ":Browser UI"), ("l_route", ":courses.reserve()\n(Flask route)"),
             ("l_svc", ":ReservationService"), ("l_csvc", ":CourseService"), ("l_db", ":MySQL Database")]
    X = {}
    for i, (nid, label) in enumerate(lanes):
        x = 40 + i * 205
        d.add(nid, "lifeline", x, 40, 170, 960, label)
        X[nid] = x + 85

    def msg(a, b, y, text, kind="arrow"):
        d.edge(src_pt=(X[a], y), tgt_pt=(X[b], y), label=text, kind=kind,
               label_dy=-9 - 8 * text.count("\n"))

    def self_msg(a, y, text):
        x = X[a]
        d.edge(src_pt=(x, y), tgt_pt=(x, y + 22), points=[(x + 45, y), (x + 45, y + 22)], label=text,
               label_pos=0.5, label_dx=95, label_dy=0)

    msg("l_student", "l_ui", 120, "1: click \"Reserve my seat\"")
    msg("l_ui", "l_student", 155, "2: show confirmation dialog", "return")
    msg("l_student", "l_ui", 190, "3: confirm")
    msg("l_ui", "l_route", 230, "4: POST /courses/{id}/reserve  (csrf_token)")
    self_msg("l_route", 255, "5: csrf_protect(),\n@student_required")
    msg("l_route", "l_svc", 310, "6: reserve_course(student_id, course_id)")
    msg("l_svc", "l_db", 350, "7: SELECT course WHERE course_id = ?")
    msg("l_db", "l_svc", 380, "8: course row (status, end_date, fee)", "return")
    msg("l_svc", "l_db", 420, "9: SELECT reservation WHERE active_key = 'sid:cid'")
    msg("l_db", "l_svc", 450, "10: none (no duplicate)", "return")
    d.add("alt", "umlframe", 470, 480, 790, 480, "alt")
    d.add("g1", "text", 540, 496, 220, 20, "[available_seats > 0]", anchor="start", bold=True)
    msg("l_svc", "l_db", 525, "11: UPDATE courses SET available_seats = available_seats − 1\n      WHERE course_id = ? AND available_seats > 0")
    msg("l_db", "l_svc", 565, "12: rowcount = 1  (row locked)", "return")
    msg("l_svc", "l_db", 605, "13: INSERT reservation (Pending, RSV-code, active_key)")
    msg("l_svc", "l_csvc", 645, "14: refresh_status(course)")
    msg("l_csvc", "l_svc", 675, "15: Available / Full", "return")
    msg("l_svc", "l_db", 710, "16: COMMIT")
    msg("l_svc", "l_route", 745, "17: Reservation", "return")
    msg("l_route", "l_ui", 780, "18: 302 → /reservations/{id}/confirmation", "return")
    msg("l_ui", "l_student", 815, "19: booking confirmation (RSV-ID)", "return")
    d.edge(src_pt=(470, 840), tgt_pt=(1260, 840), kind="dashline")
    d.add("g2", "text", 540, 852, 260, 20, "[else: available_seats = 0]", anchor="start", bold=True)
    msg("l_db", "l_svc", 885, "20: rowcount = 0", "return")
    msg("l_svc", "l_route", 915, "21: raise CourseFullError → ROLLBACK", "return")
    msg("l_route", "l_ui", 945, "22: flash(\"Course is full\")", "return")
    return d


def activity_reserve():
    d = Diagram("08_activity_reserve", "Figure 8: UML Activity Diagram - Course Reservation and Cancellation", 1000, 1180)
    cx = 470
    d.add("start", "start", cx - 12, 20, 24, 24)
    d.add("a1", "action", cx - 150, 70, 300, 46, "Browse / search / filter courses")
    d.add("a2", "action", cx - 150, 145, 300, 50, "Open course details and view\nlive seat availability")
    d.add("dec_login", "decision", cx - 90, 225, 180, 76, "Logged in?")
    d.add("a_login", "action", 720, 238, 220, 50, "Log in or register")
    d.add("a3", "action", cx - 150, 330, 300, 50, "Click \"Reserve my seat\" and\nconfirm in dialog")
    d.add("dec_open", "decision", cx - 100, 410, 200, 80, "Course open &\nnot ended?")
    d.add("dec_dup", "decision", cx - 100, 520, 200, 80, "Already holds active\nreservation?")
    d.add("dec_seat", "decision", cx - 100, 630, 200, 80, "Seat available?\n(atomic UPDATE)")
    d.add("e1", "action", 40, 425, 220, 50, "Show \"reservations not\nopen / course ended\"", fill="#fef2f2", stroke="#c81e1e")
    d.add("e2", "action", 40, 535, 220, 50, "Show \"already have an\nactive reservation\"", fill="#fef2f2", stroke="#c81e1e")
    d.add("e3", "action", 40, 645, 220, 50, "Show \"course is full\"", fill="#fef2f2", stroke="#c81e1e")
    d.add("a4", "action", cx - 150, 740, 300, 50, "Decrement seat, create reservation\n(status = Pending, unique ID)")
    d.add("a5", "action", cx - 150, 815, 300, 46, "Set course status Full if 0 seats")
    d.add("a6", "action", cx - 150, 885, 300, 50, "Display booking confirmation\nwith reservation ID")
    d.add("dec_cancel", "decision", cx - 100, 960, 200, 80, "Student cancels before\nstart date?")
    d.add("a7", "action", 720, 975, 240, 50, "Status = Cancelled,\nseat restored (+1)", fill="#ecfdf3", stroke="#15803d")
    d.add("merge", "decision", cx - 20, 1070, 40, 40, "")
    d.add("end", "end", cx - 14, 1135, 28, 28)
    for a, b in [("start", "a1"), ("a1", "a2"), ("a2", "dec_login"), ("a3", "dec_open"), ("a4", "a5"), ("a5", "a6"), ("a6", "dec_cancel"), ("merge", "end")]:
        d.edge(a, b)
    d.edge("dec_login", "a3", "[yes]", label_dx=22, label_dy=0)
    d.edge("dec_login", "a_login", "[no]")
    d.edge("a_login", "a2", points=[(830, 170)])
    d.edge("dec_open", "dec_dup", "[yes]", label_dx=22, label_dy=0)
    d.edge("dec_open", "e1", "[no]")
    d.edge("dec_dup", "dec_seat", "[no]", label_dx=20, label_dy=0)
    d.edge("dec_dup", "e2", "[yes]")
    d.edge("dec_seat", "a4", "[yes]", label_dx=22, label_dy=0)
    d.edge("dec_seat", "e3", "[no]")
    d.edge("dec_cancel", "a7", "[yes]")
    d.edge("dec_cancel", "merge", "[no]", label_dx=20, label_dy=0)
    d.edge("a7", "merge", points=[(840, 1090)])
    # error branches flow down the left margin into the final merge node
    for e in ("e1", "e2", "e3"):
        d.edge(e, "merge", points=[(25, d.nodes[e].cy), (25, 1090)])
    return d


def er_diagram():
    d = Diagram("09_er_diagram", "Figure 9: Entity Relationship Diagram (Chen Notation)", 1700, 1160)
    ents = {"CATEGORY": (90, 420), "COURSE": (600, 420), "RESERVATION": (1200, 420),
            "STUDENT": (1200, 800), "ADMIN": (600, 800)}
    for name, (x, y) in ents.items():
        d.add(name, "entity", x, y, 170, 54, name, size=13)
    rels = {"BELONGS_TO": (370, 412, "CATEGORY", "COURSE", "1", "N"),
            "HAS": (930, 412, "COURSE", "RESERVATION", "1", "N"),
            "MAKES": (1220, 600, "STUDENT", "RESERVATION", "1", "N"),
            "MANAGES": (620, 600, "ADMIN", "COURSE", "M", "N")}
    for name, (x, y, a, b, ca, cb) in rels.items():
        d.add(name, "rel", x, y, 130, 70, name.replace("_", " "), bold=True, size=11)
        d.edge(a, name, kind="line", end_labels=[(0.25, ca)])
        d.edge(name, b, kind="line", end_labels=[(0.75, cb)])

    def attrs(entity, names, start_deg, end_deg, rings):
        """Spread attribute ellipses on an arc; consecutive attributes alternate between rings."""
        e = d.nodes[entity]
        n = len(names)
        for i, attr in enumerate(names):
            ang = math.radians(start_deg + (end_deg - start_deg) * (i / max(n - 1, 1)))
            rx, ry = rings[i % len(rings)]
            w = max(96, len(attr) * 7 + 22)
            ax, ay = e.cx + rx * math.cos(ang) - w / 2, e.cy - ry * math.sin(ang) - 16
            nid = f"{entity}_{attr}"
            d.add(nid, "attr", ax, ay, w, 32, attr, underline=i == 0, size=11)
            d.edge(entity, nid, kind="line")

    attrs("CATEGORY", ["category_id", "name", "description"], 135, 45, [(160, 120)])
    attrs("COURSE", ["course_id", "course_code", "title", "description", "instructor_name", "duration_weeks",
                     "fee", "level", "max_seats", "available_seats", "start_date", "end_date", "status"],
          150, 25, [(300, 170), (430, 320)])
    attrs("RESERVATION", ["reservation_id", "reservation_code", "status", "active_key", "amount", "reserved_at",
                          "cancelled_at", "admin_remarks"], 120, -10, [(190, 140), (280, 240)])
    attrs("STUDENT", ["student_id", "full_name", "email", "phone", "password_hash", "is_active", "created_at"],
          205, 345, [(220, 120), (300, 210)])
    attrs("ADMIN", ["admin_id", "username", "full_name", "email", "password_hash"], 205, 335, [(220, 140)])
    d.add("legend", "text", 30, 1120, 1640, 24,
          "Rectangle = entity  ·  Diamond = relationship  ·  Ellipse = attribute  ·  Underlined = primary key  ·  1 / N / M = cardinality  ·  MANAGES is a logical relationship (not stored)",
          italic=True, color="#475569", size=11)
    return d


def database_schema():
    d = Diagram("10_database_schema", "Figure 10: Physical Database Design (MySQL schema)", 1290, 640)
    d.table_box("categories", 30, 60, 250, "categories", [
        ("PK", "category_id", "INT AI"), ("UQ", "name", "VARCHAR(60)"), ("", "description", "VARCHAR(255)")])
    d.table_box("courses", 330, 40, 290, "courses", [
        ("PK", "course_id", "INT AI"), ("UQ", "course_code", "VARCHAR(20)"), ("", "title", "VARCHAR(150)"),
        ("", "description", "TEXT"), ("", "instructor_name", "VARCHAR(100)"), ("FK", "category_id", "INT"),
        ("", "duration_weeks", "INT"), ("", "fee", "DECIMAL(10,2)"), ("", "level", "ENUM"), ("", "max_seats", "INT"),
        ("", "available_seats", "INT"), ("", "start_date", "DATE"), ("", "end_date", "DATE"), ("", "status", "ENUM"),
        ("", "created_at", "DATETIME"), ("", "updated_at", "DATETIME")])
    d.table_box("reservations", 680, 140, 290, "reservations", [
        ("PK", "reservation_id", "INT AI"), ("UQ", "reservation_code", "VARCHAR(24)"), ("FK", "student_id", "INT"),
        ("FK", "course_id", "INT"), ("", "status", "ENUM"), ("UQ", "active_key", "VARCHAR(40) NULL"),
        ("", "amount", "DECIMAL(10,2)"), ("", "reserved_at", "DATETIME"), ("", "updated_at", "DATETIME"),
        ("", "cancelled_at", "DATETIME NULL"), ("", "admin_remarks", "VARCHAR(255)")])
    d.table_box("students", 1020, 40, 250, "students", [
        ("PK", "student_id", "INT AI"), ("", "full_name", "VARCHAR(100)"), ("UQ", "email", "VARCHAR(120)"),
        ("", "phone", "VARCHAR(15)"), ("", "password_hash", "VARCHAR(255)"), ("", "is_active", "BOOLEAN"),
        ("", "created_at", "DATETIME"), ("", "last_login", "DATETIME")])
    d.table_box("admins", 30, 330, 250, "admins", [
        ("PK", "admin_id", "INT AI"), ("UQ", "username", "VARCHAR(50)"), ("", "full_name", "VARCHAR(100)"),
        ("UQ", "email", "VARCHAR(120)"), ("", "password_hash", "VARCHAR(255)"), ("", "created_at", "DATETIME"),
        ("", "last_login", "DATETIME")])
    # FK arrows run from the referencing column row to the referenced primary key row
    d.edge("courses", "categories", kind="arrow", src_pt=(330, 180), points=[(305, 180), (305, 100)], tgt_pt=(280, 100),
           end_labels=[(0.0, "N"), (0.92, "1")])
    d.edge("reservations", "courses", kind="arrow", src_pt=(680, 240), points=[(650, 240), (650, 80)], tgt_pt=(620, 80),
           end_labels=[(0.0, "N"), (0.92, "1")])
    d.edge("reservations", "students", kind="arrow", src_pt=(970, 220), points=[(995, 220), (995, 80)], tgt_pt=(1020, 80),
           end_labels=[(0.0, "N"), (0.92, "1")])
    d.add("note", "note", 330, 440, 640, 185,
          "Integrity rules\n"
          "• chk_course_available_seats: 0 ≤ available_seats ≤ max_seats\n"
          "• chk_course_dates: end_date ≥ start_date;  chk_course_fee: fee ≥ 0\n"
          "• uq_reservation_active (active_key = 'student_id:course_id' while Pending/Confirmed,\n"
          "   NULL when Cancelled/Rejected) → no duplicate active reservation\n"
          "• ON DELETE RESTRICT (category) · ON DELETE CASCADE (student, course → reservations)\n"
          "• FKs: fk_course_category, fk_reservation_course, fk_reservation_student\n"
          "• Indexes: title, category_id, level, status, student_id, course_id", size=11.5)
    d.add("note2", "note", 1000, 440, 270, 120,
          "Normal form: 3NF\nAll non-key attributes depend\non the key, the whole key and\nnothing but the key.", size=11.5)
    return d


def state_reservation():
    d = Diagram("11_state_reservation", "Figure 11: UML State Machine Diagram - Reservation Life-cycle", 1100, 560)
    d.add("init", "start", 40, 248, 24, 24)
    d.add("pending", "state", 180, 230, 160, 60, "Pending", bold=True)
    d.add("confirmed", "state", 520, 70, 160, 60, "Confirmed", bold=True, fill="#dcfce7", stroke="#15803d")
    d.add("cancelled", "state", 520, 380, 160, 60, "Cancelled", bold=True, fill="#f1f5f9", stroke="#64748b")
    d.add("rejected", "state", 840, 230, 160, 60, "Rejected", bold=True, fill="#fee2e2", stroke="#c81e1e")
    d.add("fin1", "end", 400, 396, 28, 28)
    d.add("fin2", "end", 1046, 246, 28, 28)
    d.edge("init", "pending", "reserve_course()\n[seat free ∧ no duplicate]\n/ seats −1", label_dy=-34, label_dx=10)
    d.edge("pending", "confirmed", "approve (admin)", label_dx=-50)
    d.edge("pending", "cancelled", "cancel (student)\n[today < start_date] / seats +1", label_dx=-30, label_dy=26)
    d.edge("confirmed", "cancelled", "cancel (student)\n[today < start_date]\n/ seats +1", label_dx=70, label_dy=0, label_pos=0.5)
    d.edge("pending", "rejected", "reject (admin) / seats +1", points=[(260, 500), (920, 500)], label_pos=0.5, label_dy=-10)
    d.edge("confirmed", "rejected", "reject (admin)\n/ seats +1", label_dx=40)
    d.edge("cancelled", "fin1")
    d.edge("rejected", "fin2")
    d.add("note", "note", 30, 60, 330, 100,
          "Invalid events (raise InvalidStateError):\n• approve on Confirmed/Cancelled/Rejected\n• cancel or reject on Cancelled/Rejected\n• cancel on/after course start date", size=11)
    return d


def state_course():
    d = Diagram("12_state_course", "Figure 12: UML State Machine Diagram - Course Status", 1000, 360)
    d.add("init", "start", 40, 160, 24, 24)
    d.add("upcoming", "state", 160, 140, 160, 60, "Upcoming", bold=True, fill="#e0f2fe")
    d.add("available", "state", 460, 140, 160, 60, "Available", bold=True, fill="#dcfce7", stroke="#15803d")
    d.add("full", "state", 780, 140, 160, 60, "Full", bold=True, fill="#fee2e2", stroke="#c81e1e")
    d.edge("init", "upcoming", "create\n[status=Upcoming]", label_dy=-22)
    d.edge("init", "available", "create [status=Available]", points=[(52, 60), (540, 60)], label_pos=0.35)
    d.edge("upcoming", "available", "admin opens enrolment", label_dy=-10)
    d.edge("available", "full", "reserve [available_seats = 0]", points=[(700, 155)], label_dy=-12)
    d.edge("full", "available", "cancel / reject / capacity ↑\n[available_seats > 0]", points=[(700, 185)], label_dy=26)
    d.edge("available", "upcoming", "admin closes enrolment", points=[(390, 230)], label_dy=14)
    return d


def cfg_reserve():
    d = Diagram("13_cfg_reserve_course", "Figure 13: Control Flow Graph of reserve_course()  -  V(G) = 7", 820, 1000)
    spine = [("n1", "1", "course = get(course_id)"), ("d2", "2", "course is None?"), ("d3", "3", "status == Upcoming?"),
             ("d4", "4", "end_date < today?"), ("d5", "5", "has_active_reservation?"), ("n6", "6", "atomic UPDATE seats − 1"),
             ("d7", "7", "rowcount == 0?"), ("n8", "8", "add Reservation; flush()"), ("d9", "9", "IntegrityError?"),
             ("n10", "10", "refresh status; COMMIT; return")]
    y = 40
    for nid, num, text in spine:
        d.add(nid, "dot", 230, y, 36, 36, num)
        d.add(nid + "_t", "text", 20, y, 200, 36, text, anchor="end", size=11.5, color="#334155")
        y += 88
    exits = {"d2": ("x2", "raise NotFoundError"), "d3": ("x3", "raise NotReservable"), "d4": ("x4", "raise NotReservable"),
             "d5": ("x5", "raise Duplicate"), "d7": ("x7", "rollback; raise CourseFull"), "d9": ("x9", "rollback; raise Duplicate")}
    for src, (nid, text) in exits.items():
        sy = d.nodes[src].y
        d.add(nid, "dot", 420, sy, 36, 36, nid[1:] + "'", fill="#c81e1e", stroke="#c81e1e")
        d.add(nid + "_t", "text", 338, sy - 30, 200, 22, text, size=11.5, color="#b91c1c")
        d.edge(src, nid, "T", label_pos=0.3, label_dy=-8)
    d.add("exit", "dot", 600, 920, 40, 40, "E", fill="#0f172a", stroke="#0f172a")
    for i in range(len(spine) - 1):
        a, b = spine[i][0], spine[i + 1][0]
        d.edge(a, b, "F" if a.startswith("d") else "", label_dx=12, label_dy=0)
    d.edge("n10", "exit", points=[(248, 940)])
    for nid in ("x2", "x3", "x4", "x5", "x7", "x9"):
        d.edge(nid, "exit", points=[(620, d.nodes[nid].cy)])
    d.add("calc", "note", 330, 820, 260, 75, "Decision nodes P = 6\nV(G) = P + 1 = 7\nV(G) = E − N + 2 = 22 − 17 + 2 = 7", size=11)
    return d


def git_branching():
    d = Diagram("14_git_branching", "Figure 14: Git Branching Strategy (simplified Git Flow)", 1200, 470)
    lanes = [("main", 80, "#15803d"), ("hotfix/*", 160, "#c81e1e"), ("release/*", 240, "#b45309"),
             ("develop", 320, "#2547d0"), ("feature/*", 400, "#7c3aed")]
    for name, y, colour in lanes:
        d.add("lbl_" + name, "text", 10, y - 12, 90, 24, name, anchor="start", bold=True, color=colour)
        d.edge(src_pt=(110, y), tgt_pt=(1180, y), kind="dashline", color="#cbd5e1")
    Y = {n: y for n, y, _ in lanes}
    C = {n: c for n, _, c in lanes}
    commits = [("c1", "main", 140, "v0.1"), ("c2", "develop", 200, ""), ("f1", "feature/*", 270, ""), ("f2", "feature/*", 340, ""),
               ("c3", "develop", 410, ""), ("f3", "feature/*", 470, ""), ("f4", "feature/*", 530, ""), ("c4", "develop", 590, ""),
               ("r1", "release/*", 660, ""), ("r2", "release/*", 720, ""), ("m1", "main", 790, "v1.0.0"), ("c5", "develop", 800, ""),
               ("h1", "hotfix/*", 900, ""), ("m2", "main", 970, "v1.0.1"), ("c6", "develop", 990, ""), ("c7", "develop", 1080, "")]
    for nid, lane, x, tag in commits:
        d.add(nid, "dot", x - 11, Y[lane] - 11, 22, 22, "", fill=C[lane], stroke=C[lane])
        if tag:
            d.add(nid + "_tag", "text", x - 40, Y[lane] - 44, 80, 20, tag, bold=True, color="#15803d")
    flow = [("c1", "c2"), ("c2", "f1"), ("f1", "f2"), ("f2", "c3"), ("c2", "c3"), ("c3", "f3"), ("f3", "f4"), ("f4", "c4"),
            ("c3", "c4"), ("c4", "r1"), ("r1", "r2"), ("r2", "m1"), ("r2", "c5"), ("c4", "c5"), ("m1", "h1"), ("h1", "m2"),
            ("h1", "c6"), ("c5", "c6"), ("c6", "c7"), ("c1", "m1"), ("m1", "m2")]
    for a, b in flow:
        d.edge(a, b, kind="arrow")
    d.add("n1", "text", 240, 425, 180, 30, "feature/reservation-module", size=11, color="#7c3aed")
    d.add("n2", "text", 470, 425, 160, 30, "feature/admin-dashboard", size=11, color="#7c3aed")
    d.add("n3", "text", 640, 255, 140, 30, "release/1.0", size=11, color="#b45309")
    d.add("n4", "text", 860, 175, 150, 30, "hotfix/seat-count", size=11, color="#c81e1e")
    return d


ALL = [class_diagram, sequence_reserve, activity_reserve, er_diagram, database_schema, state_reservation,
       state_course, cfg_reserve, git_branching]
