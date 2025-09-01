import time
import random


def human_delay(min_sec=0.5, max_sec=1.5):
    """Random human-like delay"""
    time.sleep(random.uniform(min_sec, max_sec))

