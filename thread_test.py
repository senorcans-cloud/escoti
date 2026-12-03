
import threading
import time


def task():

    for i in range(5):

        print("Hilo secundario:", i)

        time.sleep(1)


worker = threading.Thread(target=task)

worker.start()


for i in range(5):

    print("Hilo principal:", i)

    time.sleep(1)


worker.join()

print("Todas las tareas terminadas.")
