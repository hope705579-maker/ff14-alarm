import tkinter as tk
import threading


class AlarmPopup:
    """
    알람 발생 시 화면에 표시되는 반투명 팝업 창
    메인 tkinter 루프에 after()로 등록하여 안전하게 실행합니다.
    """

    def __init__(self, message, root, duration=6, muted=False):
        """
        message  : 팝업에 표시할 텍스트
        root     : 메인 tkinter 창 (Toplevel 생성에 필요)
        duration : 팝업이 보여지는 시간 (초)
        muted    : 음소거 여부
        """
        self.message  = message
        self.root     = root
        self.duration = duration
        self.muted    = muted

    def show(self):
        """메인 스레드에서 팝업 생성 (after로 예약)"""
        self.root.after(0, self._create_popup)

    def _create_popup(self):
        """실제 팝업 창 생성"""
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.attributes("-alpha", 0.0)
        win.configure(bg="#1a1a2e")

        # ── 화면 중앙 위쪽 배치 ──────────────────────
        screen_w = win.winfo_screenwidth()
        screen_h = win.winfo_screenheight()
        popup_w  = 500
        popup_h  = 140
        x = (screen_w - popup_w) // 2
        y = screen_h // 6
        win.geometry(f"{popup_w}x{popup_h}+{x}+{y}")

        # ── 팝업 내용 ─────────────────────────────────
        tk.Label(
            win,
            text="⏰  알람",
            font=("Malgun Gothic", 13, "bold"),
            bg="#1a1a2e",
            fg="#a29bfe",
            pady=6
        ).pack()

        tk.Frame(win, bg="#a29bfe", height=1).pack(fill="x", padx=24)

        tk.Label(
            win,
            text=self.message,
            font=("Malgun Gothic", 16),
            bg="#1a1a2e",
            fg="#ffffff",
            wraplength=460,
            pady=12
        ).pack()

        if self.muted:
            tk.Label(
                win,
                text="🔇 음소거",
                font=("Malgun Gothic", 9),
                bg="#1a1a2e",
                fg="#636e72"
            ).pack()

        # 클릭하면 바로 닫기
        win.bind("<Button-1>", lambda e: win.destroy())

        # ── 페이드 애니메이션 ─────────────────────────
        def fade_in(step=0):
            if not win.winfo_exists():
                return
            win.attributes("-alpha", step / 20)
            if step < 20:
                win.after(30, fade_in, step + 1)
            else:
                win.after(self.duration * 1000, fade_out, 20)

        def fade_out(step=20):
            if not win.winfo_exists():
                return
            win.attributes("-alpha", step / 20)
            if step > 0:
                win.after(30, fade_out, step - 1)
            else:
                win.destroy()

        win.after(100, fade_in)


# 단독 테스트용
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  # 메인 창 숨기기

    popup = AlarmPopup(
        message  = "리셋 시간입니다! 일일 임무를 확인하세요.",
        root     = root,
        duration = 4
    )
    popup.show()

    root.after(6000, root.destroy)
    root.mainloop()