# coding=utf-8


import json
import os
import time
import random
import shutil
import subprocess
import cv2    
import time
import datetime
import logging
import mysql.connector
from mysql.connector import errorcode



def exec_sql(sql_str):
    try:
        conn = mysql.connector.connect(host='192.168.31.85',user='enic',password='enic@1234',database='gradio_db')
        cursor = conn.cursor()
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            logging.info("Something is wrong with your user name or password")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            logging.info("Database does not exist")
        else:
            logging.info(err)
    
    try:
        logging.info('sql_str:%s', sql_str)
        cursor.execute(sql_str)
        conn.commit()
        cursor.close()
        conn.close()
    except :
        logging.info('exec_sql exec error')

    return sql_str


