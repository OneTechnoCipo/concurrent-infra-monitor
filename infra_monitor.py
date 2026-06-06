import concurrent.futures
import json
import logging
import os
import psutil
import signal
import time
from functools import partial

class Scanner:
    def __init__(self, ip_list):
        self.ip_list = ip_list
        self.results = []

    def scan_ip(self, ip):
        try:
            result = {"ip_address": ip, "status": "success"}
            self.results.append(result)
        except Exception as e:
            result = {"ip_address": ip, "status": "failure"}
            self.results.append(result)

    def run(self):
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = {executor.submit(partial(self.scan_ip, ip)): ip for ip in self.ip_list}
            for future in concurrent.futures.as_completed(futures):
                ip = futures[future]
                try:
                    result = future.result()
                    print(f"Scanned {ip} with result: {result}")
                except Exception as e:
                    print(f"Error scanning {ip}: {e}")

class Monitor:
    def __init__(self):
        self.system_info = {}

    def get_system_info(self):
        self.system_info["cpu_usage"] = psutil.cpu_percent()
        self.system_info["ram_usage"] = psutil.virtual_memory().percent
        disk_usage = {}
        for mount in psutil.disk_partitions():
            disk_usage[mount.device] = mount.mountpoint + ": " + str(psutil.disk_usage(mount.device).percent)
        self.system_info["disk_space"] = disk_usage

    def run(self):
        while True:
            self.get_system_info()
            print(json.dumps(self.system_info, indent=4))
            time.sleep(1)

class Logger:
    def __init__(self, log_dir):
        self.log_dir = log_dir
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        file_handler = logging.FileHandler(os.path.join(log_dir, "log.json"))
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

    def log_report(self, report_data):
        with open(os.path.join(self.log_dir, "log.json"), "w") as f:
            json.dump(report_data, f, indent=4)

class Utils:
    @staticmethod
    def handle_signal(signal, frame):
        print("Signal caught. Exiting...")
        exit(0)

def main():
    scanner = Scanner(["192.168.1.100", "192.168.1.101"])
    monitor = Monitor()
    logger = Logger("logs")
    utils = Utils()

    try:
        signal.signal(signal.SIGINT, partial(utils.handle_signal, None))
        scanner.run()
        monitor.run()
    except KeyboardInterrupt:
        print("KeyboardInterrupt caught. Exiting...")
        exit(0)
    except Exception as e:
        print(f"Error: {e}")
        exit(1)

if __name__ == "__main__":
    main()