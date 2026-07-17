"""
ClockIn Reminder
================
Lembra voce de bater o ponto perto dos seus horarios de trabalho,
sorteando um horario aleatorio de -6 a +6 minutos em torno de cada
horario base. Assim seus registros nunca ficam sempre no mesmo minuto.

Nao precisa instalar nada: usa apenas modulos nativos do Python no Windows.

Basta rodar:
    python clockin_reminder.py
"""

import os
import sys
import time
import random
import ctypes
import threading
import datetime as dt

# ======================= CONFIGURACAO =======================

# Seus horarios de trabalho (formato "HH:MM", 24h)
WORK_TIMES = ["08:00", "12:00", "13:00", "17:00"]

# Variacao aleatoria em minutos (para mais e para menos)
JITTER_MIN = 6

# Lembrar apenas em dias de semana (segunda a sexta)?
WEEKDAYS_ONLY = True

# Idioma do alerta: "pt" (portugues), "en" (ingles) ou "es" (espanhol)
LANG = "pt"

# Arquivo de log (fica na mesma pasta do script)
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ponto_log.txt")

# ============================================================


# Textos do alerta em cada idioma. {time} vira o horario sugerido.
TRANSLATIONS = {
    "pt": {
        "title": "Bater o Ponto!",
        "text": (
            "Hora de bater o ponto!\n\n"
            "REGISTRE AGORA:   {time}\n\n"
            "(clique em OK depois de registrar)"
        ),
    },
    "en": {
        "title": "Clock In!",
        "text": (
            "Time to clock in!\n\n"
            "CLOCK IN NOW:   {time}\n\n"
            "(click OK after you clock in)"
        ),
    },
    "es": {
        "title": "Fichar!",
        "text": (
            "Hora de fichar!\n\n"
            "FICHA AHORA:   {time}\n\n"
            "(haz clic en OK despues de fichar)"
        ),
    },
}


def t(key: str) -> str:
    """Retorna o texto traduzido para o idioma configurado (fallback: pt)."""
    lang = LANG if LANG in TRANSLATIONS else "pt"
    return TRANSLATIONS[lang][key]


# Flags da MessageBox do Windows (Win32 API)
MB_OK = 0x00000000
MB_ICONINFORMATION = 0x00000040
MB_SYSTEMMODAL = 0x00001000       # aparece na frente de tudo
MB_SETFOREGROUND = 0x00010000     # traz para o primeiro plano


def log(msg: str) -> None:
    """Escreve no console e no arquivo de log."""
    line = f"[{dt.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def beep_loop(stop_event: threading.Event) -> None:
    """Toca beeps ate a caixa de dialogo ser fechada."""
    import winsound
    while not stop_event.is_set():
        try:
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except RuntimeError:
            pass
        # espera ate 3s, mas para na hora se o evento for setado
        stop_event.wait(3)


def notify(base_str: str, suggested_str: str) -> None:
    """Mostra o alerta na tela com som ate ser fechado."""
    log(f"LEMBRETE disparado (base {base_str}) -> registre as {suggested_str}")

    stop_event = threading.Event()
    beeper = threading.Thread(target=beep_loop, args=(stop_event,), daemon=True)
    beeper.start()

    titulo = t("title")
    texto = t("text").format(time=suggested_str)
    flags = MB_OK | MB_ICONINFORMATION | MB_SYSTEMMODAL | MB_SETFOREGROUND

    # MessageBoxW bloqueia ate o usuario clicar OK
    ctypes.windll.user32.MessageBoxW(0, texto, titulo, flags)

    stop_event.set()  # para os beeps


def build_schedule(day: dt.date):
    """
    Monta a lista de lembretes de um dia: para cada horario base,
    sorteia um deslocamento de -JITTER_MIN a +JITTER_MIN minutos.

    Retorna lista de tuplas (datetime_do_lembrete, base_str, sugerido_str)
    ordenada por horario.
    """
    schedule = []
    for base_str in WORK_TIMES:
        h, m = map(int, base_str.split(":"))
        base_dt = dt.datetime.combine(day, dt.time(h, m))
        offset = random.randint(-JITTER_MIN, JITTER_MIN)
        reminder_dt = base_dt + dt.timedelta(minutes=offset)
        suggested_str = f"{reminder_dt:%H:%M}"
        schedule.append((reminder_dt, base_str, suggested_str))
    schedule.sort(key=lambda x: x[0])
    return schedule


def is_workday(day: dt.date) -> bool:
    if WEEKDAYS_ONLY:
        return day.weekday() < 5  # 0=segunda ... 4=sexta
    return True


def sleep_until(target: dt.datetime) -> None:
    """Dorme ate o horario alvo, acordando de tempos em tempos."""
    while True:
        now = dt.datetime.now()
        remaining = (target - now).total_seconds()
        if remaining <= 0:
            return
        time.sleep(min(remaining, 30))  # acorda no maximo a cada 30s


def format_schedule(schedule) -> str:
    return ", ".join(f"{s[2]} (base {s[1]})" for s in schedule)


def main() -> None:
    log("=" * 50)
    log("ClockIn Reminder iniciado.")
    log(f"Horarios base: {', '.join(WORK_TIMES)} | variacao +/-{JITTER_MIN} min")
    log(f"Dias uteis apenas: {'sim' if WEEKDAYS_ONLY else 'nao'}")

    while True:
        today = dt.date.today()

        if not is_workday(today):
            # Nao e dia util: dorme ate a proxima meia-noite e recalcula
            tomorrow = dt.datetime.combine(today + dt.timedelta(days=1), dt.time(0, 1))
            log(f"Hoje nao e dia util. Dormindo ate {tomorrow:%Y-%m-%d %H:%M}.")
            sleep_until(tomorrow)
            continue

        schedule = build_schedule(today)
        pendentes = [s for s in schedule if s[0] > dt.datetime.now()]

        if pendentes:
            log(f"Lembretes de hoje ({today:%d/%m}): {format_schedule(pendentes)}")
        else:
            log(f"Nenhum lembrete restante hoje ({today:%d/%m}).")

        for reminder_dt, base_str, suggested_str in pendentes:
            if dt.date.today() != today:
                break  # virou o dia enquanto esperava; recalcula
            sleep_until(reminder_dt)
            if dt.datetime.now().date() == today:
                notify(base_str, suggested_str)

        # Terminou os lembretes de hoje -> dorme ate 00:01 do proximo dia
        next_day = dt.datetime.combine(today + dt.timedelta(days=1), dt.time(0, 1))
        log(f"Lembretes de hoje concluidos. Dormindo ate {next_day:%Y-%m-%d %H:%M}.")
        sleep_until(next_day)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("ClockIn Reminder encerrado pelo usuario.")
        sys.exit(0)
