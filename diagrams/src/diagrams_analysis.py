"""Analysis-level diagrams: architecture, DFD levels 0-2, use case, module decomposition."""
from diagram_lib import Diagram


def architecture():
    d = Diagram("01_system_architecture", "Figure 1: System Architecture of the Online Course Reservation System", 1100, 800)
    d.add("f_client", "frame", 50, 40, 1000, 120, "CLIENT TIER  (frontend/)")
    d.add("browser", "round", 90, 80, 230, 60, "Web Browser\n(Student / Administrator)", bold=True)
    d.add("html", "round", 435, 80, 230, 60, "HTML5 + CSS3 pages\n(Jinja2 templates, style.css)")
    d.add("js", "round", 780, 80, 230, 60, "JavaScript (app.js)\nvalidation · dialogs · fetch()")

    d.add("f_web", "frame", 50, 200, 1000, 150, "WEB / CONTROLLER TIER  (Flask 3 - backend/app/routes)")
    for i, (nid, label) in enumerate([("bp_main", "main\nlanding page"), ("bp_auth", "auth\nlogin · register"),
                                      ("bp_courses", "courses\nbrowse · reserve"), ("bp_student", "student\ndashboard · cancel"),
                                      ("bp_admin", "admin\nCRUD · approve"), ("bp_api", "api\nJSON endpoints")]):
        d.add(nid, "rect", 75 + i * 128, 245, 116, 52, label)
    d.add("security", "note", 860, 235, 175, 95, "security.py\n• session login\n• role decorators\n• CSRF tokens\n• safe redirects", size=11)

    d.add("f_svc", "frame", 50, 390, 1000, 130, "BUSINESS LOGIC TIER  (backend/app/services)")
    for i, (nid, label) in enumerate([("s_auth", "auth_service\nregister · authenticate"), ("s_course", "course_service\nsearch · CRUD · status"),
                                      ("s_res", "reservation_service\nreserve · cancel · approve"), ("s_rep", "report_service\nstatistics · reports"),
                                      ("s_val", "validators\ninput rules")]):
        d.add(nid, "round", 75 + i * 195, 435, 180, 60, label)

    d.add("f_data", "frame", 50, 560, 1000, 95, "DATA ACCESS TIER")
    d.add("orm", "rect", 150, 595, 470, 45, "SQLAlchemy ORM models (models.py)\nCategory · Student · Admin · Course · Reservation", fill="#f1f5f9")
    d.add("driver", "rect", 700, 595, 250, 45, "PyMySQL driver\n(connection pool)", fill="#f1f5f9")

    d.add("db", "cylinder", 420, 690, 260, 90, "MySQL 8.0 (InnoDB)\ncourse_reservation_db")
    d.add("env", "note", 780, 700, 240, 70, ".env  +  config.py\nSECRET_KEY · DB_HOST · DB_USER\nDB_PASSWORD · DB_NAME", size=11)

    d.edge("browser", "bp_courses", "HTTP GET / POST\n(HTML forms, CSRF token)", kind="both", label_dx=-80, label_dy=0)
    d.edge("js", "bp_api", "fetch() → JSON", kind="both", label_dx=50, label_dy=0)
    d.edge("bp_student", "s_res", "function calls", label_dx=55, label_dy=0)
    d.edge("bp_courses", "s_course", "", )
    d.edge("bp_auth", "s_auth", "")
    d.edge("bp_admin", "s_rep", "")
    d.edge("s_res", "orm", "ORM queries,\ntransactions", label_dx=-60, label_dy=0)
    d.edge("orm", "driver", "SQL")
    d.edge("driver", "db", "TCP :3306", label_dx=45)
    d.edge("env", "f_data", "", kind="dashed", points=[(900, 680)])
    d.edge("html", "browser", "rendered pages", kind="arrow", label_dy=-10)
    return d


def dfd_level0():
    d = Diagram("02_dfd_level0_context", "Figure 2: Context-Level (Level 0) Data Flow Diagram", 1000, 520)
    d.add("student", "external", 50, 215, 160, 70, "STUDENT")
    d.add("admin", "external", 790, 215, 160, 70, "ADMINISTRATOR")
    d.add("sys", "process", 370, 140, 260, 220, "0.0\nOnline Course\nReservation\nSystem", size=13)
    d.edge("student", "sys", "Registration details, login credentials,\nsearch & filter criteria,\nreservation / cancellation requests",
           points=[(290, 150)], label_pos=0.35, label_dy=-38)
    d.edge("sys", "student", "Course list & details, seat availability,\nbooking confirmation (reservation ID),\nreservation history",
           points=[(290, 350)], label_pos=0.65, label_dy=40)
    d.edge("admin", "sys", "Admin credentials, course data\n(add / edit / delete),\napprove / reject decisions",
           points=[(710, 150)], label_pos=0.35, label_dy=-38)
    d.edge("sys", "admin", "Dashboard statistics, student list,\nreservation list, seat monitor,\nreports (CSV)",
           points=[(710, 350)], label_pos=0.65, label_dy=40)
    d.add("legend", "text", 250, 470, 500, 30, "External entities: rectangles  ·  Process: circle  ·  Arrows: data flows",
          italic=True, color="#64748b")
    return d


def dfd_level1():
    d = Diagram("03_dfd_level1", "Figure 3: Level 1 Data Flow Diagram", 1240, 900)
    d.add("student", "external", 30, 400, 140, 60, "STUDENT")
    d.add("admin", "external", 1070, 400, 140, 60, "ADMINISTRATOR")
    P = {"p1": (250, 40, "1.0\nRegister &\nAuthenticate"), "p2": (250, 250, "2.0\nBrowse & Search\nCourses"),
         "p3": (250, 470, "3.0\nReserve\nSeat"), "p4": (250, 690, "4.0\nCancel\nReservation"),
         "p5": (830, 40, "5.0\nManage\nCourses"), "p6": (830, 300, "6.0\nManage\nReservations"),
         "p7": (830, 600, "7.0\nGenerate\nReports")}
    for nid, (x, y, label) in P.items():
        d.add(nid, "process", x, y, 170, 120, label)
    S = {"d1": (540, 40, "D1 | Students"), "d4": (540, 130, "D4 | Admins"), "d5": (540, 300, "D5 | Categories"),
         "d2": (540, 410, "D2 | Courses"), "d3": (540, 640, "D3 | Reservations")}
    for nid, (x, y, label) in S.items():
        d.add(nid, "store", x, y, 180, 42, label)
    # student flows
    d.edge("student", "p1", "registration /\nlogin details", points=[(100, 100)], label_pos=0.6, label_dx=-5, label_dy=-16)
    d.edge("student", "p2", "search / filter\ncriteria", label_pos=0.55, label_dx=40, label_dy=8)
    d.edge("p2", "student", "course list, details,\nseat availability", points=[(130, 340)], label_pos=0.3, label_dy=-26, label_dx=-40)
    d.edge("student", "p3", "reservation\nrequest", label_pos=0.45, label_dy=-14, label_dx=20)
    d.edge("p3", "student", "booking\nconfirmation", points=[(160, 590)], label_pos=0.35, label_dy=18, label_dx=-20)
    d.edge("student", "p4", "cancel\nrequest", points=[(100, 750)], label_pos=0.55, label_dx=-30)
    # process <-> stores
    d.edge("p1", "d1", "new student /\ncredentials", label_dy=-14)
    d.edge("d4", "p1", "admin credentials", label_dy=12)
    d.edge("d2", "p2", "course data", label_pos=0.55, label_dy=-10)
    d.edge("d5", "p2", "categories", label_dy=-10)
    d.edge("p3", "d2", "seat −1", label_dy=-8)
    d.edge("p3", "d3", "reservation\n(Pending)", label_pos=0.75, label_dx=-10, label_dy=18)
    d.edge("p4", "d3", "status =\nCancelled", label_dy=14)
    d.edge("p4", "d2", "seat +1", points=[(470, 600)], label_pos=0.85, label_dx=-28, label_dy=0)
    # admin flows
    d.edge("admin", "p1", "admin login", points=[(1140, 20), (335, 20)], label_pos=0.4)
    d.edge("admin", "p5", "course details", points=[(1140, 100)], label_pos=0.6, label_dy=-10)
    d.edge("p5", "d2", "insert / update /\ndelete course", points=[(790, 431)], label_pos=0.35, label_dx=45, label_dy=0)
    d.edge("d5", "p5", "categories", label_pos=0.4, label_dy=-10)
    d.edge("admin", "p6", "approve /\nreject", label_pos=0.45, label_dy=-14)
    d.edge("p6", "d3", "status update", label_pos=0.25, label_dx=-40, label_dy=0)
    d.edge("p6", "d2", "seat +1 on\nreject", label_pos=0.6, label_dy=12)
    d.edge("d3", "p7", "reservations", label_pos=0.5, label_dy=-10)
    d.edge("d2", "p7", "courses", label_pos=0.82, label_dx=-30, label_dy=0)
    d.edge("p7", "admin", "reports &\nstatistics", label_pos=0.5, label_dy=-16)
    return d


def dfd_level2():
    d = Diagram("04_dfd_level2_reserve", "Figure 4: Level 2 DFD - Decomposition of Process 3.0 \"Reserve Seat\"", 1120, 640)
    d.add("student", "external", 20, 270, 130, 60, "STUDENT")
    d.add("p31", "process", 200, 240, 170, 120, "3.1\nVerify Session\n& Course Status")
    d.add("p32", "process", 400, 60, 170, 120, "3.2\nCheck Duplicate\nReservation")
    d.add("p33", "process", 610, 240, 170, 120, "3.3\nLock & Decrement\nSeat (atomic)")
    d.add("p34", "process", 860, 60, 170, 120, "3.4\nCreate\nReservation Record")
    d.add("p35", "process", 860, 420, 170, 120, "3.5\nUpdate Course\nStatus")
    d.add("p36", "process", 400, 400, 170, 120, "3.6\nGenerate\nConfirmation")
    d.add("d1", "store", 20, 140, 170, 42, "D1 | Students")
    d.add("d2", "store", 630, 560, 180, 42, "D2 | Courses")
    d.add("d3", "store", 610, 20, 190, 42, "D3 | Reservations")
    d.edge("student", "p31", "reservation request\n(course_id)", label_dy=-22)
    d.edge("d1", "p31", "session /\nstudent_id", label_pos=0.5, label_dx=30)
    d.edge("d2", "p31", "status, end date", points=[(285, 581)], label_pos=0.3, label_dy=-10)
    d.edge("p31", "p32", "valid request", label_dx=-40)
    d.edge("p31", "student", "error: not open /\nended / not found", points=[(240, 400), (50, 400)], label_pos=0.45, label_dy=-16)
    d.edge("d3", "p32", "active_key lookup", label_pos=0.5, label_dy=-10)
    d.edge("p32", "p33", "no duplicate", label_dx=45)
    d.edge("p33", "d2", "UPDATE available_seats − 1\nWHERE seats > 0", label_pos=0.45, label_dx=95)
    d.edge("p33", "p34", "seat held", label_dx=35)
    d.edge("p34", "d3", "INSERT reservation\n(Pending, active_key)", label_pos=0.5, label_dy=26)
    d.edge("p34", "p35", "reservation_id", label_dx=50)
    d.edge("p35", "d2", "status Full /\nAvailable", label_pos=0.5, label_dy=16)
    d.edge("p35", "p36", "COMMIT", label_pos=0.25, label_dy=-10)
    d.edge("p36", "student", "reservation ID &\nbooking confirmation", points=[(120, 460)], label_pos=0.45, label_dy=18)
    return d


def use_case():
    d = Diagram("05_use_case_diagram", "Figure 5: UML Use Case Diagram", 1100, 900)
    d.add("boundary", "frame", 170, 30, 790, 820, "Online Course Reservation System")
    d.add("visitor", "actor", 60, 90, 44, 80, "Visitor")
    d.add("student", "actor", 60, 470, 44, 80, "Student")
    d.add("admin", "actor", 1010, 380, 44, 80, "Administrator")
    W, H = 200, 52
    c1 = {"uc_register": (70, "Register Account"), "uc_browse": (160, "Browse Courses"),
          "uc_details": (250, "View Course Details"), "uc_reserve": (380, "Reserve Course"),
          "uc_cancel": (480, "Cancel Reservation"), "uc_myres": (580, "View My Reservations\n& History"),
          "uc_profile": (670, "Manage Profile")}
    for nid, (y, label) in c1.items():
        d.add(nid, "usecase", 210, y, W, H, label)
    c2 = {"uc_search": (160, "Search & Filter\nCourses"), "uc_seats": (300, "Check Seat\nAvailability"),
          "uc_confirm": (410, "Receive Booking\nConfirmation")}
    for nid, (y, label) in c2.items():
        d.add(nid, "usecase", 460, y, W, H, label)
    d.add("uc_login", "usecase", 330, 750, 180, H, "Login")
    d.add("uc_logout", "usecase", 590, 750, 180, H, "Logout")
    c3 = {"uc_dashboard": (70, "View Admin\nDashboard"), "uc_monitor": (170, "Monitor Seat\nAvailability"),
          "uc_courses": (280, "Manage Courses\n(Add / Edit / Delete)"), "uc_students": (380, "View Registered\nStudents"),
          "uc_manage_res": (480, "Manage Reservations\n(Approve / Reject)"), "uc_reports": (580, "Generate Reports\n& Statistics")}
    for nid, (y, label) in c3.items():
        d.add(nid, "usecase", 720, y, W, H, label)
    for uc in ("uc_register", "uc_browse", "uc_details"):
        d.edge("visitor", uc, kind="line")
    d.edge("student", "visitor", kind="inherit", tgt_pt=(82, 198))
    for uc in ("uc_reserve", "uc_cancel", "uc_myres", "uc_profile"):
        d.edge("student", uc, kind="line")
    d.edge("student", "uc_login", kind="line", src_pt=(82, 570), points=[(82, 776)])
    d.edge("student", "uc_logout", kind="line", src_pt=(82, 570), points=[(82, 830), (680, 830)])
    for uc in c3:
        d.edge("admin", uc, kind="line")
    d.edge("admin", "uc_logout", kind="line", src_pt=(1032, 480), points=[(1032, 776)])
    d.edge("admin", "uc_login", kind="line", src_pt=(1032, 480), points=[(1032, 845), (420, 845)])
    d.edge("uc_search", "uc_browse", "«extend»", kind="dashed", label_dy=-8)
    d.edge("uc_reserve", "uc_seats", "«include»", kind="dashed", label_dy=-8)
    d.edge("uc_details", "uc_seats", "«include»", kind="dashed", label_dy=-8)
    d.edge("uc_reserve", "uc_confirm", "«include»", kind="dashed", label_dy=-8)
    d.edge("uc_cancel", "uc_myres", "«extend»", kind="dashed", label_dx=40, label_dy=0)
    d.edge("uc_monitor", "uc_dashboard", "«extend»", kind="dashed", label_dx=38, label_dy=0)
    d.add("note", "note", 440, 560, 230, 70, "All Student and Administrator\nuse cases (except Register and\nBrowse) «include» Login.", size=11)
    return d


def module_decomposition():
    d = Diagram("15_module_decomposition", "Figure 15: Module Decomposition Diagram", 1240, 560)
    d.add("root", "round", 470, 20, 300, 56, "Online Course Reservation System\n(EduReserve)", bold=True, fill="#2547d0", stroke="#1e3a8a")
    mods = [
        ("m_student", "1. Student Module", "• Registration\n• Login / Logout\n• Profile management\n• Student dashboard\n• My reservations\n• Reservation history"),
        ("m_course", "2. Course Module", "• Course catalogue\n• Search by name / category\n• Filter: level, duration,\n  availability\n• Course details\n• Status: Available / Full /\n  Upcoming"),
        ("m_res", "3. Reservation Module", "• Reserve seat (atomic)\n• Duplicate prevention\n• Seat auto-update\n• Cancel & restore seat\n• Unique reservation ID\n• Booking confirmation"),
        ("m_admin", "4. Administrator Module", "• Admin login\n• Admin dashboard\n• Course CRUD\n• Student management\n• Approve / reject\n• Reports & CSV export"),
        ("m_common", "5. Common Services", "• Input validation\n• Password hashing\n• Session & CSRF security\n• Error handling\n• JSON API\n• Configuration (.env)"),
    ]
    for i, (nid, title, body) in enumerate(mods):
        x = 20 + i * 244
        d.add(nid, "rect", x, 140, 220, 46, title, bold=True, fill="#e0e7ff", stroke="#2547d0")
        d.add(nid + "_b", "note", x, 220, 220, 180, body, size=11.5)
        d.edge("root", nid, kind="line", points=[(620, 108), (x + 110, 108)])
        d.edge(nid, nid + "_b", kind="line")
    d.add("files", "text", 20, 430, 1200, 90,
          "Implementation mapping:  Student → routes/student.py, routes/auth.py, services/auth_service.py   ·   Course → routes/courses.py, services/course_service.py\n"
          "Reservation → services/reservation_service.py   ·   Administrator → routes/admin.py, services/report_service.py   ·   Common → security.py, validators.py, config.py, routes/api.py",
          italic=True, color="#475569", size=11.5)
    return d


ALL = [architecture, dfd_level0, dfd_level1, dfd_level2, use_case, module_decomposition]
