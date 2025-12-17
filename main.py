# настройка голоса и микрофона 
import json
import pyaudio
from vosk import Model, KaldiRecognizer
import pygame
pygame.mixer.init()
# для работы с открытием программ
import subprocess
import os
import winreg
import ctypes
# библиотека времени
from datetime import datetime

nameAssistant = "пятница"

fileLogs = "logs.txt"
# 'w' = перезапись (удаляет старое)
# 'a' = добавление (сохраняет старое + добавляет новое)
# 'r' = чтение (только читает)
# 'x' = создание (только если файла нет)
def updateLog(answer):
    try:
        with open(fileLogs, "a", encoding="utf-8") as file:
            timeLog = f"[{getDataTime('дата время')}]"
            file.write(f"{timeLog} {answer}\n")
            print(f"{timeLog} Обновление логов")
    except Exception as e:
        print(f"Ошибка с логами: {e}")


def playSoundActivation():
    try:
        if os.path.exists("imHere.mp3"):
            sound = pygame.mixer.Sound("imHere.mp3")
            sound.play()
        else:
            updateLog("Не найден звук: 'imHere.mp3'")
    except Exception as e:
        updateLog(f"Ошибка воспроизведения звука 'imHere.mp3': {e}")


def openProgramm(userText):
    words = userText.split()
    
    if "открой" not in words or words.index("открой") + 1 >= len(words):
        return "Не указано, что открыть"
    
    programmName = words[words.index("открой") + 1]

    # Программы с известными командами
    programms = {
        "блокнот": "notepad",
        "калькулятор": "calc",
        "проводник": "explorer", 
        "паинт": "mspaint",
        "эксель": "excel",
        "иксэль": "excel",
        "браузер": "msedge",
        "слово": "winword",
        "ворд": "winword",
    }

    if programmName in programms:
        try:
            os.system(f"start {programms[programmName]}")
            return f"Открываю {programmName}"
        except Exception as e:
            return f"Ошибка при открытии {programmName}: {e}"
    else:
        try:
            os.system(f'start shell:AppsFolder\{programmName}')
            return f"Ищу и открываю {programmName}"
        except Exception as e:
            return f"Не удалось найти {programmName}: {e}"
        

def getDataTime(command):
    try:
        now = datetime.now()
        if "дата" in command and "время" in command:
            day = now.day
            month = now.month
            year = now.year
            hour = now.hour
            minute = now.minute
            return  f"{day}.{month}.{year} {hour}:{minute}"
        elif "дата" in command and "время" not in command:
            day = now.day
            month = now.month
            year = now.year
            return  f"{day}.{month}.{year}"
        elif "время" in command and "дата" not in command:
            hour = now.hour
            minute = now.minute
            return  f"{hour}:{minute}"
    except Exception as e:
        updateLog(f"Ошибка получения даты: {e}")


def stopProgramm():
    global shouldWorking
    shouldWorking = False
    return "(ノへ￣、)"


def sleepMode():
    try:
        os.system("rundll32.exe user32.dll,LockWorkStation")
    except Exception as e:
        updateLog(f"Проблема со спящим режимом: {e}") 


MODEL_PATH = "model"
shouldWorking = True
# Флаг для отслеживания состояния ассистента
assistantActive = False

# Инициализация модели
model = Model(MODEL_PATH)
recognizer = KaldiRecognizer(model, 16000)

# Настройка аудиопотока
p = pyaudio.PyAudio()
stream = p.open(
    format=pyaudio.paInt16,
    channels=1,
    rate=16000,
    input=True,
    frames_per_buffer=4000
)

def processCommand(command):
    commands = {
        "открой": lambda: print(openProgramm(command)),
        "привет": lambda: print("(｡･∀･)ﾉﾞ"),
        "время": lambda: print(f"Сейчас {getDataTime(command)}"),
        "дата": lambda: print(f"Сейчас {getDataTime(command)}"),
        "выведи": lambda: print(command),
        "режим ожидания": lambda: print("(∪.∪ )...zzz"),
        "стоп": lambda: print(stopProgramm()),
        "блок": lambda: sleepMode(),
    }

    for key, action in commands.items():
        if key in command:
            action()
            return


print("Программа запущенна (для закрытия нажмите Ctrl+C или дайте пятнице команду 'стоп')")


try:
    if not os.path.exists(fileLogs):
        with open(fileLogs, "w", encoding="utf-8"):
            pass
    while shouldWorking:
        # Чтение данных с микрофона
        data = stream.read(4000)
        
        # Распознавание речи
        if recognizer.AcceptWaveform(data):
            result = recognizer.Result()
            userText = json.loads(result)["text"]
            
            userText = userText.lower()
            if userText:
                if userText.startswith(nameAssistant) and not assistantActive:
                    if userText == nameAssistant:
                        print("( ╹◡╹)?")
                        playSoundActivation()
                        assistantActive = True
                    elif len(userText) > len(nameAssistant):
                        playSoundActivation()
                        processCommand(userText)
                        assistantActive = False
                elif assistantActive:
                    processCommand(userText)
                    assistantActive = False
except KeyboardInterrupt:
    pass
finally:
    stream.stop_stream()
    stream.close()
    p.terminate()
    print("Завершение работы...")
