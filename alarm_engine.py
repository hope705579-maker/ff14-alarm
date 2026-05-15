import threading
import time
from eorzea_time import get_real_time, get_eorzea_time
from popup import AlarmPopup


class Alarm:
    """
    알람 하나를 표현하는 클래스
    """

    def __init__(self, alarm_id, hour, minute, message, muted=False, time_type="real"):
        self.alarm_id  = alarm_id
        self.hour      = hour
        self.minute    = minute
        self.message   = message
        self.muted     = muted
        self.time_type = time_type
        self.fired     = False   # 이번 분에 이미 울렸는지 여부

    def to_display(self):
        prefix = "ET" if self.time_type == "eorzea" else "현실"
        mute   = "🔇" if self.muted else "🔔"
        return f"{mute}  [{prefix}]  {self.hour:02d}:{self.minute:02d}  —  {self.message}"


class AlarmEngine:
    """
    백그라운드에서 매 초마다 시간을 확인하고
    알람 조건이 맞으면 팝업을 띄우는 엔진
    """

    def __init__(self, root, on_alarm_fired=None):
        self.alarms         = []
        self.next_id        = 0
        self.running        = False
        self.root           = root
        self.on_alarm_fired = on_alarm_fired

        # 직전 분(minute) 값을 저장 — 분이 바뀌는 순간 감지용
        self.last_real_minute   = -1
        self.last_eorzea_minute = -1

    def add_alarm(self, hour, minute, message, muted=False, time_type="real"):
        alarm = Alarm(
            alarm_id  = self.next_id,
            hour      = hour,
            minute    = minute,
            message   = message,
            muted     = muted,
            time_type = time_type
        )
        self.alarms.append(alarm)
        self.next_id += 1
        return alarm

    def remove_alarm(self, alarm_id):
        self.alarms = [a for a in self.alarms if a.alarm_id != alarm_id]

    def _check_alarms(self):
        real_h,   real_m,   real_s   = get_real_time()
        eorzea_h, eorzea_m, eorzea_s = get_eorzea_time()

        # ── 현실 시간: 분이 바뀐 순간인지 확인 ──────
        real_minute_changed = (real_m != self.last_real_minute)
        if real_minute_changed:
            self.last_real_minute = real_m

        # ── ET: 분이 바뀐 순간인지 확인 ─────────────
        eorzea_minute_changed = (eorzea_m != self.last_eorzea_minute)
        if eorzea_minute_changed:
            self.last_eorzea_minute = eorzea_m

        for alarm in self.alarms:
            if alarm.fired:
                continue

            if alarm.time_type == "real":
                # 현실: 분이 바뀐 순간 + 시/분 일치
                if real_minute_changed:
                    if alarm.hour == real_h and alarm.minute == real_m:
                        alarm.fired = True
                        self._fire_alarm(alarm)

            else:
                # ET: 분이 바뀐 순간 + 시/분 일치
                if eorzea_minute_changed:
                    if alarm.hour == eorzea_h and alarm.minute == eorzea_m:
                        alarm.fired = True
                        self._fire_alarm(alarm)

        # ── fired 초기화 ──────────────────────────────
        # 현실: 매 분 초기화 (해당 분이 지난 알람만)
        for alarm in self.alarms:
            if alarm.fired:
                if alarm.time_type == "real":
                    if not (alarm.hour == real_h and alarm.minute == real_m):
                        alarm.fired = False
                else:
                    if not (alarm.hour == eorzea_h and alarm.minute == eorzea_m):
                        alarm.fired = False

    def _fire_alarm(self, alarm):
        print(f"[알람 발동] {alarm.to_display()}")

        popup = AlarmPopup(
            message  = alarm.message,
            root     = self.root,
            duration = 6,
            muted    = alarm.muted
        )
        popup.show()

        if not alarm.muted:
            self._play_sound()

        if self.on_alarm_fired:
            self.on_alarm_fired(alarm)

    def _play_sound(self):
        try:
            import pygame
            pygame.mixer.init()
            pygame.mixer.music.load("assets/alarm.wav")
            pygame.mixer.music.play()
        except FileNotFoundError:
            import winsound
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except Exception as e:
            print(f"[소리 오류] {e}")

    def start(self):
        self.running = True
        thread = threading.Thread(target=self._loop, daemon=True)
        thread.start()
        print("[엔진] 알람 감시 시작")

    def stop(self):
        self.running = False
        print("[엔진] 알람 감시 중지")

    def _loop(self):
        while self.running:
            self._check_alarms()
            time.sleep(0.3)  # ET 감지 누락 방지를 위해 0.3초로 단축