import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from eorzea_time import format_real_time, format_eorzea_time
from alarm_engine import AlarmEngine


class AlarmApp:
    """
    메인 UI 클래스
    모든 창/버튼/입력칸을 여기서 관리합니다.
    """

    def __init__(self):
        # ── 메인 창 설정 ──────────────────────────────
        self.root = tk.Tk()
        self.root.title("FF14 알람 — 에오르제아 시간")
        self.root.geometry("600x680")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a2e")

        # ── 알람 엔진 초기화 ──────────────────────────
        self.engine = AlarmEngine(root=self.root, on_alarm_fired=self.on_alarm_fired)
        self.engine.start()

        # ── UI 구성 ───────────────────────────────────
        self._build_clock_frame()    # 시계 표시
        self._build_input_frame()    # 알람 입력
        self._build_list_frame()     # 알람 목록

        # ── 시계 업데이트 시작 ────────────────────────
        self._update_clock()

        # ── 창 닫을 때 엔진 정지 ─────────────────────
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ──────────────────────────────────────────────────
    # 시계 프레임
    # ──────────────────────────────────────────────────
    def _build_clock_frame(self):
        frame = tk.Frame(self.root, bg="#16213e", pady=16)
        frame.pack(fill="x", padx=20, pady=(20, 0))

        # 제목
        tk.Label(
            frame,
            text="⚔  FF14 알람 매니저",
            font=("Malgun Gothic", 14, "bold"),
            bg="#16213e",
            fg="#a29bfe"
        ).pack()

        # 시계 표시 영역
        clock_inner = tk.Frame(frame, bg="#16213e")
        clock_inner.pack(pady=(10, 4))

        # 현실 시간
        tk.Label(
            clock_inner,
            text="현실",
            font=("Malgun Gothic", 10),
            bg="#16213e",
            fg="#636e72"
        ).grid(row=0, column=0, padx=(0, 6))

        self.real_clock_label = tk.Label(
            clock_inner,
            text="00:00:00",
            font=("Consolas", 26, "bold"),
            bg="#16213e",
            fg="#ffffff"
        )
        self.real_clock_label.grid(row=0, column=1, padx=(0, 30))

        # 에오르제아 시간
        tk.Label(
            clock_inner,
            text="ET",
            font=("Malgun Gothic", 10),
            bg="#16213e",
            fg="#636e72"
        ).grid(row=0, column=2, padx=(0, 6))

        self.eorzea_clock_label = tk.Label(
            clock_inner,
            text="ET 00:00",
            font=("Consolas", 26, "bold"),
            bg="#16213e",
            fg="#a29bfe"
        )
        self.eorzea_clock_label.grid(row=0, column=3)

    # ──────────────────────────────────────────────────
    # 알람 입력 프레임
    # ──────────────────────────────────────────────────
    def _build_input_frame(self):
        frame = tk.LabelFrame(
            self.root,
            text="  알람 추가  ",
            font=("Malgun Gothic", 10),
            bg="#1a1a2e",
            fg="#a29bfe",
            bd=1,
            relief="groove"
        )
        frame.pack(fill="x", padx=20, pady=16)

        # ── 시간 타입 선택 ────────────────────────────
        type_frame = tk.Frame(frame, bg="#1a1a2e")
        type_frame.pack(fill="x", padx=16, pady=(12, 6))

        tk.Label(
            type_frame,
            text="시간 종류",
            font=("Malgun Gothic", 10),
            bg="#1a1a2e",
            fg="#b2bec3",
            width=8,
            anchor="w"
        ).pack(side="left")

        self.time_type_var = tk.StringVar(value="real")

        tk.Radiobutton(
            type_frame,
            text="현실 시간",
            variable=self.time_type_var,
            value="real",
            font=("Malgun Gothic", 10),
            bg="#1a1a2e",
            fg="#ffffff",
            selectcolor="#2d3436",
            activebackground="#1a1a2e",
            activeforeground="#ffffff"
        ).pack(side="left", padx=(0, 16))

        tk.Radiobutton(
            type_frame,
            text="에오르제아 시간 (ET)",
            variable=self.time_type_var,
            value="eorzea",
            font=("Malgun Gothic", 10),
            bg="#1a1a2e",
            fg="#a29bfe",
            selectcolor="#2d3436",
            activebackground="#1a1a2e",
            activeforeground="#a29bfe"
        ).pack(side="left")

        # ── 시간 입력 ─────────────────────────────────
        time_frame = tk.Frame(frame, bg="#1a1a2e")
        time_frame.pack(fill="x", padx=16, pady=6)

        tk.Label(
            time_frame,
            text="시간 설정",
            font=("Malgun Gothic", 10),
            bg="#1a1a2e",
            fg="#b2bec3",
            width=8,
            anchor="w"
        ).pack(side="left")

        # 시 스피너
        self.hour_var = tk.StringVar(value="00")
        tk.Spinbox(
            time_frame,
            from_=0, to=23,
            textvariable=self.hour_var,
            width=4,
            format="%02.0f",
            font=("Consolas", 13),
            bg="#2d3436",
            fg="#ffffff",
            buttonbackground="#2d3436",
            insertbackground="#ffffff",
            relief="flat"
        ).pack(side="left")

        tk.Label(
            time_frame,
            text=" : ",
            font=("Consolas", 14, "bold"),
            bg="#1a1a2e",
            fg="#ffffff"
        ).pack(side="left")

        # 분 스피너
        self.minute_var = tk.StringVar(value="00")
        tk.Spinbox(
            time_frame,
            from_=0, to=59,
            textvariable=self.minute_var,
            width=4,
            format="%02.0f",
            font=("Consolas", 13),
            bg="#2d3436",
            fg="#ffffff",
            buttonbackground="#2d3436",
            insertbackground="#ffffff",
            relief="flat"
        ).pack(side="left")

        # ── 메시지 입력 ───────────────────────────────
        msg_frame = tk.Frame(frame, bg="#1a1a2e")
        msg_frame.pack(fill="x", padx=16, pady=6)

        tk.Label(
            msg_frame,
            text="메시지",
            font=("Malgun Gothic", 10),
            bg="#1a1a2e",
            fg="#b2bec3",
            width=8,
            anchor="w"
        ).pack(side="left")

        self.message_var = tk.StringVar()
        tk.Entry(
            msg_frame,
            textvariable=self.message_var,
            font=("Malgun Gothic", 11),
            bg="#2d3436",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            width=34
        ).pack(side="left", ipady=4)

        # ── 음소거 + 추가 버튼 ────────────────────────
        btn_frame = tk.Frame(frame, bg="#1a1a2e")
        btn_frame.pack(fill="x", padx=16, pady=(6, 14))

        self.muted_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            btn_frame,
            text="🔇  음소거",
            variable=self.muted_var,
            font=("Malgun Gothic", 10),
            bg="#1a1a2e",
            fg="#b2bec3",
            selectcolor="#2d3436",
            activebackground="#1a1a2e",
            activeforeground="#ffffff"
        ).pack(side="left")

        tk.Button(
            btn_frame,
            text="＋  알람 추가",
            command=self._add_alarm,
            font=("Malgun Gothic", 11, "bold"),
            bg="#6c5ce7",
            fg="#ffffff",
            activebackground="#a29bfe",
            activeforeground="#ffffff",
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2"
        ).pack(side="right")

    # ──────────────────────────────────────────────────
    # 알람 목록 프레임
    # ──────────────────────────────────────────────────
    def _build_list_frame(self):
        frame = tk.LabelFrame(
            self.root,
            text="  등록된 알람  ",
            font=("Malgun Gothic", 10),
            bg="#1a1a2e",
            fg="#a29bfe",
            bd=1,
            relief="groove"
        )
        frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # 목록 + 스크롤바
        list_frame = tk.Frame(frame, bg="#1a1a2e")
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.alarm_listbox = tk.Listbox(
            list_frame,
            font=("Malgun Gothic", 11),
            bg="#16213e",
            fg="#dfe6e9",
            selectbackground="#6c5ce7",
            selectforeground="#ffffff",
            relief="flat",
            bd=0,
            highlightthickness=0,
            yscrollcommand=scrollbar.set,
            activestyle="none"
        )
        self.alarm_listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.alarm_listbox.yview)

        # 삭제 버튼
        tk.Button(
            frame,
            text="🗑  선택 알람 삭제",
            command=self._remove_alarm,
            font=("Malgun Gothic", 10),
            bg="#2d3436",
            fg="#ff7675",
            activebackground="#d63031",
            activeforeground="#ffffff",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2"
        ).pack(pady=(0, 10))

    # ──────────────────────────────────────────────────
    # 기능 메서드
    # ──────────────────────────────────────────────────
    def _update_clock(self):
        """매 500ms마다 시계 업데이트"""
        self.real_clock_label.config(text=format_real_time())
        self.eorzea_clock_label.config(text=format_eorzea_time())
        self.root.after(500, self._update_clock)

    def _add_alarm(self):
        """알람 추가 버튼 클릭 시"""
        try:
            hour    = int(self.hour_var.get())
            minute  = int(self.minute_var.get())
        except ValueError:
            messagebox.showerror("오류", "시간을 올바르게 입력해주세요.")
            return

        message   = self.message_var.get().strip()
        muted     = self.muted_var.get()
        time_type = self.time_type_var.get()

        if not message:
            messagebox.showwarning("알림", "메시지를 입력해주세요.")
            return

        alarm = self.engine.add_alarm(
            hour      = hour,
            minute    = minute,
            message   = message,
            muted     = muted,
            time_type = time_type
        )

        self.alarm_listbox.insert(tk.END, f"  {alarm.to_display()}")
        self.message_var.set("")   # 메시지 입력칸 초기화

    def _remove_alarm(self):
        """선택된 알람 삭제"""
        selected = self.alarm_listbox.curselection()
        if not selected:
            messagebox.showwarning("알림", "삭제할 알람을 선택해주세요.")
            return

        index = selected[0]
        alarm = self.engine.alarms[index]
        self.engine.remove_alarm(alarm.alarm_id)
        self.alarm_listbox.delete(index)

    def on_alarm_fired(self, alarm):
        """알람 발동 시 목록에서 시각적으로 표시 (메인 스레드에서 실행)"""
        self.root.after(0, self._flash_alarm, alarm)

    def _flash_alarm(self, alarm):
        """울린 알람 항목을 잠깐 강조 표시"""
        for i, a in enumerate(self.engine.alarms):
            if a.alarm_id == alarm.alarm_id:
                self.alarm_listbox.itemconfig(i, bg="#6c5ce7", fg="#ffffff")
                # 3초 후 원래 색으로 복원
                self.root.after(3000, lambda i=i: self.alarm_listbox.itemconfig(
                    i, bg="#16213e", fg="#dfe6e9"
                ))
                break

    def _on_close(self):
        """창 닫을 때 엔진 정지 후 종료"""
        self.engine.stop()
        self.root.destroy()

    def run(self):
        """앱 실행"""
        self.root.mainloop()


# ── 진입점 ────────────────────────────────────────────
if __name__ == "__main__":
    app = AlarmApp()
    app.run()