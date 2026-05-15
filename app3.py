# pip install apscheduler sqlalchemy
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)

sched = BlockingScheduler(
    jobstores={'default': SQLAlchemyJobStore(url='sqlite:///jobs.db')},
    executors={'default': ThreadPoolExecutor(max_workers=10)},
    job_defaults={'coalesce': True, 'max_instances': 1, 'misfire_grace_time': 300},
    timezone='America/Santiago'
)

def etl_diario():
    print(f'[{datetime.now()}] Corriendo ETL diario...')

def chequeo_salud():
    print(f'[{datetime.now()}] Health check...')

def reporte_lunes():
    print(f'[{datetime.now()}] Reporte semanal...')

if __name__ == '__main__':
    # replace_existing=True evita errores si el job ya existe en jobs.db tras un reinicio
    sched.add_job(etl_diario, CronTrigger(hour=6, minute=0), id='etl_diario', replace_existing=True)
    sched.add_job(chequeo_salud, IntervalTrigger(minutes=15), id='chequeo_salud', replace_existing=True)
    sched.add_job(reporte_lunes, CronTrigger(day_of_week='mon', hour=9), id='reporte_lunes', replace_existing=True)

    sched.start()  # bloquea hasta Ctrl+C
