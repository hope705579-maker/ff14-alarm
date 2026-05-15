import time
from datetime import datetime

# 에오르제아 시간 배율
# 현실 70분 = 에오르제아 24시간
EORZEA_RATIO = 3600 * 24 / (70 * 60)  # ≈ 20.571

def get_eorzea_time():
    """
    현재 에오르제아 시간을 반환합니다.
    반환값: (시, 분, 초) 튜플
    """
    unix_time = time.time()
    eorzea_seconds = unix_time * EORZEA_RATIO
    total_seconds_in_day = int(eorzea_seconds) % 86400

    hours   = total_seconds_in_day // 3600
    minutes = (total_seconds_in_day % 3600) // 60
    seconds = total_seconds_in_day % 60

    return hours, minutes, seconds

def get_real_time():
    """
    현재 현실 시간을 반환합니다.
    반환값: (시, 분, 초) 튜플
    """
    now = datetime.now()
    return now.hour, now.minute, now.second

def format_eorzea_time():
    """에오르제아 시간을 문자열로 반환 (예: 'ET 08:32')"""
    h, m, s = get_eorzea_time()
    return f"ET {h:02d}:{m:02d}"

def format_real_time():
    """현실 시간을 문자열로 반환 (예: '14:05:32')"""
    h, m, s = get_real_time()
    return f"{h:02d}:{m:02d}:{s:02d}"


# 이 파일을 직접 실행하면 테스트 동작
if __name__ == "__main__":
    print("=== 시간 테스트 ===")
    for i in range(5):
        print(f"현실: {format_real_time()}  |  에오르제아: {format_eorzea_time()}")
        time.sleep(1)