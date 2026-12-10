from celery_app import celery
import time


@celery.task
def add(x,y):
    time.sleep(5)
    return x + y

@celery.task
def mul(x,y):

    return x*y


