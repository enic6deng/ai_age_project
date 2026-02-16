# coding=utf-8


from email.mime import audio
from email.policy import default
from enum import auto
import json
import os
import time
import random
import shutil
import subprocess
import sys
import configparser
import logging
    


AUTO_DIR = "D:\\data_center\\video_out\\auto"
AUTO_DOING_DIR = "D:\\data_center\\video_out\\auto_doing"
AUTO_DONE_DIR = "D:\\data_center\\video_out\\auto_done"
AGE_VIDEO_PROJECT = "D:\\data_center\\ai_age_project"
OUTPUT_DIR = "D:\\data_center\\ComfyUI_windows_portable_5060ti\\ComfyUI\\output"


sys.path.append(AGE_VIDEO_PROJECT)
from gradio_mysql import exec_sql
cf = configparser.ConfigParser()


def assembly_video(task_id, video_full_path):
    logging.info('assembly_video is begining')
    config_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_assembly.conf')
    logging.info('config_file: %s', config_file)
    cf.read(config_file, encoding='utf-8')
    video_input_dir = cf.get('beauty2_assembly_conf', 'video_input_dir') 
    logging.info('system config: video_input_dir %s ', video_input_dir)

    cf.set('beauty2_assembly_conf', 'video_input_dir', video_full_path) 
    with open(config_file, 'w', encoding='utf-8') as configfile:
        cf.write(configfile)

    cmd_str = AGE_VIDEO_PROJECT + '\\age_video_assembly.bat'
    #cmd_str = 'D:\\data_center\\ComfyUI_windows_portable_5060ti\\python_embeded\\python  D:\\data_center\\ai_age_project\\age_video_assembly.py'
    try:
        logging.info(f'command: {cmd_str}')
        result = subprocess.run(cmd_str, check=True, capture_output=True, text=True)
        logging.info(f"assembly_video  was successful")
    except subprocess.CalledProcessError as e:
        logging.info(f"assembly_video failed: \n{e.stderr}")
    except FileNotFoundError:
        logging.info(f"error ")

    return 

def data_sync(task_id):
    path = os.path.join(AUTO_DONE_DIR, task_id)
    if not os.path.exists(path):
        os.mkdir(path)

    path_png = os.path.join(path, 'png_dir')
    if not os.path.exists(path_png):
        os.mkdir(path_png)

    path_video = os.path.join(path, 'video_dir')
    if not os.path.exists(path_video):
        os.mkdir(path_video)
    

    dest_path = os.path.join(AUTO_DONE_DIR, task_id)
    finaly_movie_path =  os.path.join(AGE_VIDEO_PROJECT, 'output')
    mp4_list = [os.path.join(finaly_movie_path,name) for name in sorted(os.listdir(finaly_movie_path)) if  name.endswith(('.mp4')) ]
    for mp4_it in mp4_list:
        if mp4_it.find(task_id) >= 0 :
            print('finaly file: ', mp4_it)
            try:
                shutil.move(mp4_it, dest_path)
                print(f"File '{mp4_it}' moved successfully to '{dest_path}'")
            except FileNotFoundError:
                print(f"Error: Source file '{mp4_it}' not found.")
            except Exception as e:
                print(f"An error occurred: {e}")

    doing_path =  os.path.join(AUTO_DOING_DIR, task_id) 
    try:
        shutil.move(doing_path, path_png)
        print(f"File '{doing_path}' moved successfully to '{path_png}'")
    except FileNotFoundError:
        print(f"Error: Source file '{path_png}' not found.")
    except Exception as e:
        print(f"An error occurred: {e}")


    comfyui_path =  os.path.join(OUTPUT_DIR, task_id) 
    try:
        shutil.move(comfyui_path, path_video)
        print(f"File '{comfyui_path}' moved successfully to '{path_video}'")
    except FileNotFoundError:
        print(f"Error: Source file '{path_video}' not found.")
    except Exception as e:
        print(f"An error occurred: {e}")


    sql_str = 'update task_status set status = \'all done\', end_time = NOW(), update_time= NOW() where task_id=\'{}\''.format(task_id)
    logging.info('detect: %s', sql_str)
    exec_sql(sql_str)
   
    cmd_str = 'scp -r {}\\*.mp4  1@192.168.31.85:E:\\data_b\\video_output\\auto_done'.format(dest_path)
    #cmd_str = 'scp -r D:\\ComfyUI_windows_portable_5060ti\\ComfyUI\\output\\{}  8@192.168.31.118:D:\\video_output\\auto'.format(str(tid))
    try:
        logging.info(f'command: {cmd_str}')
        result = subprocess.run(cmd_str, check=True, capture_output=True, text=True)
        logging.info(f"scp  was successful")
    except subprocess.CalledProcessError as e:
        print(f"Video merge failed: \n{e.stderr}")
    except FileNotFoundError:
        logging.info(f"error ")

    return

def handler_sfef_video(video_full_path, new_full_path, task_id):
    return

def check_sfef(video_full_path, png_full_path, task_id):
    conf_list = [os.path.join(png_full_path,name) for name in sorted(os.listdir(png_full_path)) if  name.endswith(('.conf')) ]
    if len(conf_list != 1):
        return 0
    try:
        logging.info('open the config file: %s', conf_list[0])
        conf_full_path = os.path.join(png_full_path, conf_list[0])
        cf_sfef = configparser.ConfigParser()
        cf_sfef.read(conf_full_path, encoding='utf-8')
        logging.info('sfef config: generate_sfef %s ', cf.get('sfef_conf', 'generate_sfef'))
    except Exception as e:
        logging.info(f"read file error: {e}")
    return 0

def check_is_done(new_full_path, task_id):
    png_list = [os.path.join(new_full_path,name) for name in sorted(os.listdir(new_full_path)) if  name.endswith(('.png')) ]
    png_num = len(png_list)
    logging.info('png_num is : %d',  png_num)

    video_full_path = os.path.join(OUTPUT_DIR, task_id)
    logging.info('video_full_path: %s',  video_full_path)
    if not os.path.isdir(video_full_path):
        logging.info('%s is not find', video_full_path)
        sql_str = 'update task_status set status = \'video: In line\', end_time = NOW(), update_time= NOW() where task_id=\'{}\''.format(task_id)
        logging.info('process1: %s', sql_str)
        exec_sql(sql_str)
        return 
           

    video_list = [os.path.join(video_full_path,name) for name in sorted(os.listdir(video_full_path)) if  name.endswith(('.mp4')) ]
    video_num = len(video_list)
    logging.info('video_num is :%s',  video_num)

    if (video_num == png_num ):
        logging.info('task_id %s is done, video_num: %s, png_num:%s', task_id, video_num, png_num)
        ret = check_sfef(video_full_path, new_full_path, task_id)
        logging.info('check_sfef ret: %s', ret)
        if (ret == 0):   #No need to process the first and last frames
            logging.info('No need to process the first and last frames')
            #assembly_video(task_id, video_full_path)
            #data_sync(task_id)
        else:
            handler_sfef_video(video_full_path, new_full_path, task_id)
    else:
        logging.info('task_id %s is doing, video_num: %s, png_num:%s', task_id, video_num, png_num)
        sql_str = 'update task_status set status = \'video: {}:{}\', end_time = NOW(), update_time= NOW() where task_id=\'{}\''.format(png_num, video_num, task_id)
        logging.info('process2: %s', sql_str)
        exec_sql(sql_str)
        #assembly_video(task_id, video_full_path)
        #data_sync(task_id)
    return 

def detect_auto_doing_dir():
    task_id = 0
    folders = []
    for item in os.listdir(AUTO_DOING_DIR):
        full_path = os.path.join(AUTO_DOING_DIR, item)
        if os.path.isdir(full_path):
            folders.append(item)
            task_id = item
    logging.info('all dir: %s',  folders)
    logging.info('task_id : %s',  task_id)

    if len(folders) > 0 :
        #full_path = os.path.join(AUTO_DOING_DIR, folders[0])
        #shutil.move(full_path, AUTO_DOING_DIR)
        for folder_it in folders:
            new_full_path = os.path.join(AUTO_DOING_DIR, folder_it)
            check_is_done(new_full_path, folder_it)
            

    return True
        


if __name__ == "__main__": 
    
    log_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_assembly_detect.log')
    logging.basicConfig(filename=log_file, filemode='a', level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info('age_video_assembly_detect is running....')
    detect_auto_doing_dir()
   
    