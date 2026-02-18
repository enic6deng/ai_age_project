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
import cv2    
from PIL import Image
import io
import cv2
from sympy import true


AUTO_DIR = "D:\\data_center\\video_out\\auto"
AUTO_DOING_DIR = "D:\\data_center\\video_out\\auto_doing"
AUTO_DONE_DIR = "D:\\data_center\\video_out\\auto_done"
AUTO_SFEF_DIR = "D:\\data_center\\video_out\\auto_sfef"
AUTO_DIGITAL_DIR = "D:\\data_center\\video_out\\auto_digital"
AGE_VIDEO_PROJECT = "D:\\data_center\\ai_age_project"
OUTPUT_DIR = "D:\\data_center\\ComfyUI_windows_portable_5060ti\\ComfyUI\\output"
INPUT_DIR = "D:\\data_center\\ComfyUI_windows_portable_5060ti\\ComfyUI\\input"
#OUTPUT_DIR = "D:\\ComfyUI_windows_portable_5060ti\\ComfyUI\\output"
#INPUT_DIR = "D:\\ComfyUI_windows_portable_5060ti\\ComfyUI\\input"
SFEF_WORKFLOW = "D:\\data_center\\ai_age_project\\workflow_video\\wan2_2_14B_sfef_ok_api.json"


sys.path.append('.\\')
sys.path.append(AGE_VIDEO_PROJECT)
from gradio_mysql import exec_sql
cf = configparser.ConfigParser()

from ai_sfef import craete_sfef_video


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

def data_sync(task_id,  video_type):
    logging.info("data_sync is begin....task_id:"+ task_id + " video_type:", video_type)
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
                logging.info("shutil.move. mp4_it:"+ mp4_it + " dest_path:", dest_path)
            except FileNotFoundError:
                print(f"Error: Source file '{mp4_it}' not found.")
            except Exception as e:
                print(f"An error occurred: {e}")
    if video_type == 'sfef':
        sfef_path =  os.path.join(AUTO_SFEF_DIR, task_id) 
        try:
            shutil.move(sfef_path, path_png)
            print(f"File '{sfef_path}' moved successfully to '{path_png}'")
            logging.info("shutil.move. sfef_path:"+ sfef_path + " path_png:", path_png)
        except FileNotFoundError:
            print(f"Error: Source file '{path_png}' not found.")
        except Exception as e:
            print(f"An error occurred: {e}")
    else:
        doing_path =  os.path.join(AUTO_DOING_DIR, task_id) 
        try:
            shutil.move(doing_path, path_png)
            print(f"File '{doing_path}' moved successfully to '{path_png}'")
            logging.info("shutil.move. doing_path:"+ doing_path + " path_png:", path_png)
        except FileNotFoundError:
            print(f"Error: Source file '{path_png}' not found.")
        except Exception as e:
            print(f"An error occurred: {e}")


    comfyui_path =  os.path.join(OUTPUT_DIR, task_id) 
    try:
        shutil.move(comfyui_path, path_video)
        print(f"File '{comfyui_path}' moved successfully to '{path_video}'")
        logging.info("shutil.move. comfyui_path:"+ comfyui_path + " path_video:", path_video)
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


def generate_sfef_video(path_video, task_id, sfef_png_path):
    full_video_path = os.path.join(path_video, task_id)
    video_list = [os.path.join(full_video_path,name) for name in sorted(os.listdir(full_video_path)) if  name.endswith(('.mp4')) ]
    if len(video_list) <= 1:
        return
    for i in range(len(video_list) - 1):
        logging.info("video_list " + video_list[i])
        video_file_name = video_list[i].split('\\')[-1][:-4]
        video_file_name_next = video_list[i+1].split('\\')[-1][:-4]
        logging.info("video_file_name: " + video_file_name + " video_file_name_next:" + video_file_name_next)
        start_png = os.path.join(sfef_png_path, video_file_name + '_end.png')
        end_png = os.path.join(sfef_png_path, video_file_name_next + '_start.png')
        logging.info("start_png: " + start_png + " end_png:" + end_png)
        workflow_template_file = SFEF_WORKFLOW
        comfyui_input_dir = INPUT_DIR
        craete_sfef_video(start_png, end_png, workflow_template_file, comfyui_input_dir, task_id, video_file_name)
    return

def extract_first_last_frames(path_video, task_id, sfef_dir):
    full_video_path = os.path.join(path_video, task_id)
    video_list = [os.path.join(full_video_path,name) for name in sorted(os.listdir(full_video_path)) if  name.endswith(('.mp4')) ]
    for video_it in video_list:
        logging.info("video_list " + video_it)
        video_file_name = video_it.split('\\')[-1]
        video_file_name2 = video_file_name[:-4]
        cap = cv2.VideoCapture(video_it)
        frame_count = cap.get(7)
        logging.info("frame_count: " + str(frame_count) )

        cap.set(cv2.CAP_PROP_POS_FRAMES, 1)
        ret, frame = cap.read()
        if ret :
            path = os.path.join(sfef_dir, video_file_name2 + '_start.png')
            cv2.imwrite(path, frame)

        end_frame = 1
        if frame_count > 4:
            end_frame = frame_count -4
        else:
            end_frame = 1
        cap.set(cv2.CAP_PROP_POS_FRAMES, end_frame)
        ret, frame = cap.read()
        if ret :
            path = os.path.join(sfef_dir, video_file_name2 + '_end.png')
            cv2.imwrite(path, frame)
        cap.release()
    return

def handler_sfef_video(video_full_path, new_full_path, task_id):
    path = os.path.join(AUTO_SFEF_DIR, task_id)
    if not os.path.exists(path):
        os.mkdir(path)
    path_png = os.path.join(path, 'png_dir')
    if not os.path.exists(path_png):
        os.mkdir(path_png)
    path_video = os.path.join(path, 'video_dir')
    if not os.path.exists(path_video):
        os.mkdir(path_video)
    sfef_video = os.path.join(path, 'sfef_dir')
    if not os.path.exists(sfef_video):
        os.mkdir(sfef_video)

    doing_path =  os.path.join(AUTO_DOING_DIR, task_id) 
    try:
        shutil.move(doing_path, path_png)
        logging.info("File of png moved successfully doing_path: " + doing_path + " to path_png: " + path_png)
    except FileNotFoundError:
        print(f"Error: Source file '{path_png}' not found.")
    except Exception as e:
        print(f"An error occurred: {e}")
        logging.info("An error occurred:", e)

    comfyui_path =  os.path.join(OUTPUT_DIR, task_id) 
    try:
        shutil.move(comfyui_path, path_video)
        print(f"File '{comfyui_path}' moved successfully to '{path_video}'")
        logging.info("File of video  moved successfully comfyui_path: " + comfyui_path + " to  path_video: " + path_video)
    except FileNotFoundError:
        print(f"Error: Source file '{path_video}' not found.")
    except Exception as e:
        print(f"An error occurred1: {e}")
        logging.info("An error occurred2:", e)

    extract_first_last_frames(path_video, task_id, sfef_video)
    generate_sfef_video(path_video, task_id, sfef_video)

    return

def check_duration_shot(video_full_path, png_full_path, task_id):
    conf_list = [os.path.join(png_full_path,name) for name in sorted(os.listdir(png_full_path)) if  name.endswith(('.conf')) ]
    ret = 0
    if len(conf_list) != 1:
        return ret
    try:
        logging.info('open the config file: %s', conf_list[0])
        conf_full_path = os.path.join(png_full_path, conf_list[0])
        cf_sfef = configparser.ConfigParser()
        cf_sfef.read(conf_full_path, encoding='utf-8')
        logging.info('duration_shot config: duration_shot %s ', cf_sfef.get('assembly_conf', 'duration_shot'))
        ret = cf_sfef.get('assembly_conf', 'duration_shot')
    except Exception as e:
        logging.info(f"read file error: {e}")
    return ret

def check_sfef(video_full_path, png_full_path, task_id):
    conf_list = [os.path.join(png_full_path,name) for name in sorted(os.listdir(png_full_path)) if  name.endswith(('.conf')) ]
    ret = 0
    if len(conf_list) != 1:
        return ret
    try:
        logging.info('open the config file: %s', conf_list[0])
        conf_full_path = os.path.join(png_full_path, conf_list[0])
        cf_sfef = configparser.ConfigParser()
        cf_sfef.read(conf_full_path, encoding='utf-8')
        logging.info('sfef config: generate_sfef %s ', cf_sfef.get('sfef_conf', 'generate_sfef'))
        ret = cf_sfef.get('sfef_conf', 'generate_sfef')
    except Exception as e:
        logging.info(f"read file error: {e}")
    return ret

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

    duration_shot = check_duration_shot(video_full_path, new_full_path, task_id)
    logging.info('task_id %s , duration_shot: %s', task_id, duration_shot)

    if ((duration_shot == '10s' and video_num ==  2*png_num) or  (duration_shot != '10s' and video_num == png_num)):
        logging.info('task_id %s is done, video_num: %s, png_num:%s', task_id, video_num, png_num)
        ret = check_sfef(video_full_path, new_full_path, task_id)
        logging.info('check_sfef ret: %s', ret)
        if ret == '1' :
            handler_sfef_video(video_full_path, new_full_path, task_id)
        else:   #No need to process the first and last frames
            logging.info('No need to process the first and last frames')
            assembly_video(task_id, video_full_path)
            data_sync(task_id, 'comm')            
    else:
        logging.info('task_id %s is doing, video_num: %s, png_num:%s', task_id, video_num, png_num)
        sql_str = 'update task_status set status = \'video: {}:{}\', end_time = NOW(), update_time= NOW() where task_id=\'{}\''.format(png_num, video_num, task_id)
        logging.info('process2: %s', sql_str)
        exec_sql(sql_str)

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
        for folder_it in folders:
            new_full_path = os.path.join(AUTO_DOING_DIR, folder_it)
            check_is_done(new_full_path, folder_it)
      
    return True

def check_digital_is_done(new_full_path, task_id):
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
    if video_num <= 0:
        return

    
    doing_path =  os.path.join(AUTO_DIGITAL_DIR, task_id) 
    done_path =  os.path.join(AUTO_DONE_DIR, task_id)
    try:
        shutil.move(doing_path, done_path)
        print(f"File '{doing_path}' moved successfully to '{done_path}'")
        logging.info("shutil.move. doing_path:"+ doing_path + " path_png:", done_path)
    except FileNotFoundError:
        print(f"Error: Source file '{done_path}' not found.")
    except Exception as e:
        print(f"An error occurred: {e}")

    comfyui_path =  os.path.join(OUTPUT_DIR, task_id) 
    try:
        shutil.move(video_list[0], done_path)
        print(f"File1 '{video_list[0]}' moved successfully to '{done_path}'")
        shutil.move(comfyui_path, done_path)
        print(f"File2 '{comfyui_path}' moved successfully to '{done_path}'")
        logging.info("shutil.move. comfyui_path:"+ comfyui_path + " path_video:", done_path)
    except FileNotFoundError:
        print(f"Error: Source file '{done_path}' not found.")
    except Exception as e:
        print(f"An error occurred: {e}")


    sql_str = 'update task_status set status = \'all done\', end_time = NOW(), update_time= NOW() where task_id=\'{}\''.format(task_id)
    logging.info('detect: %s', sql_str)
    exec_sql(sql_str)
   
    
    cmd_str = 'scp -r {}\\*.mp4  1@192.168.31.85:E:\\data_b\\video_output\\auto_done'.format(done_path)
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

def detect_auto_digital_dir():
    task_id = 0
    folders = []
    for item in os.listdir(AUTO_DIGITAL_DIR):
        full_path = os.path.join(AUTO_DIGITAL_DIR, item)
        if os.path.isdir(full_path):
            folders.append(item)
            task_id = item
    logging.info('digital dir: %s',  folders)
    logging.info('task_id : %s',  task_id)

    if len(folders) > 0 :
        for folder_it in folders:
            new_full_path = os.path.join(AUTO_DIGITAL_DIR, folder_it)
            check_digital_is_done(new_full_path, folder_it)
    return

def move_sfef_video(task_id):
    logging.info('move_sfef_video is begin')
    if task_id == None:
        return
    video_full_path = os.path.join(OUTPUT_DIR, task_id)
    logging.info('video_full_path: %s',  video_full_path)
    if not os.path.isdir(video_full_path):
        logging.info('video_full_path dir is error')
        return
    video_list = [os.path.join(video_full_path,name) for name in sorted(os.listdir(video_full_path)) if  name.endswith(('.mp4')) ]
    path = os.path.join(AUTO_SFEF_DIR, task_id)
    dest_path = os.path.join(os.path.join(path, 'video_dir'), task_id)    
    for mp4_it in video_list:
        try:
            shutil.move(mp4_it, dest_path)
            print(f"File '{mp4_it}' moved successfully to '{dest_path}'")
            logging.info('shutil.move, mp4_it:'+ mp4_it + ' dest_path:' + dest_path)
        except FileNotFoundError:
            print(f"Error: Source file '{mp4_it}' not found.")
        except Exception as e:
            print(f"An error occurred: {e}")
    #shutil.rmtree(video_full_path)
    
    return

def check_sfef_is_done(new_full_path, task_id):
    new_full_path2 = os.path.join(new_full_path, 'sfef_dir')
    png_list = [os.path.join(new_full_path2,name) for name in sorted(os.listdir(new_full_path2)) if  name.endswith(('.png')) ]
    png_num = len(png_list)
    logging.info('sfef png_num is : %d',  png_num)

    video_full_path = os.path.join(OUTPUT_DIR, task_id)
    logging.info('video_full_path: %s',  video_full_path)
    if not os.path.isdir(video_full_path):
        logging.info('%s is not find', video_full_path)
        sql_str = 'update task_status set status = \'video: sfef In line\', end_time = NOW(), update_time= NOW() where task_id=\'{}\''.format(task_id)
        logging.info('process1: %s', sql_str)
        exec_sql(sql_str)
        return 
    video_list = [os.path.join(video_full_path,name) for name in sorted(os.listdir(video_full_path)) if  name.endswith(('.mp4')) ]
    video_num = len(video_list)
    logging.info('video_num is :%s',  video_num)

    if (video_num == (png_num/2 -1) ):
        logging.info('sfef task_id %s is done, video_num: %s, png_num:%s', task_id, video_num, png_num)
        move_sfef_video(task_id)
        path_full = os.path.join(AUTO_SFEF_DIR, task_id)
        path_full2 = os.path.join(path_full, "video_dir")
        path_full3 = os.path.join(path_full2, task_id)
        assembly_video(task_id, path_full3)
        data_sync(task_id, 'sfef')            
    else:
        logging.info('sfef task_id %s is doing, video_num: %s, png_num:%s', task_id, video_num, png_num)
        sql_str = 'update task_status set status = \'video:sfef {:.0f}:{}\', end_time = NOW(), update_time= NOW() where task_id=\'{}\''.format(png_num/2-1, video_num, task_id)
        logging.info('process2: %s', sql_str)
        exec_sql(sql_str)

    return

def detech_auto_sfef_dir():
    task_id = 0
    folders = []
    for item in os.listdir(AUTO_SFEF_DIR):
        full_path = os.path.join(AUTO_SFEF_DIR, item)
        if os.path.isdir(full_path):
            folders.append(item)
            task_id = item
    logging.info('sfef dir all dir: %s',  folders)
    logging.info('task_id : %s',  task_id)
    if len(folders) > 0 :
        for folder_it in folders:
            new_full_path = os.path.join(AUTO_SFEF_DIR, folder_it)
            check_sfef_is_done(new_full_path, folder_it)

    return

if __name__ == "__main__": 
    
    log_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_assembly_detect.log')
    logging.basicConfig(filename=log_file, filemode='a', level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info('age_video_assembly_detect is running....==============================')
    detect_auto_doing_dir()
    detech_auto_sfef_dir()
    detect_auto_digital_dir()
   
    