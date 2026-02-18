
import configparser
import json
from urllib import request
import os
import numpy as np
import sys
import inspect
import argparse
import shutil
import sys
import time

import ffmpeg
import subprocess
import logging


AGE_VIDEO_PROJECT = "D:\\data_center\\ai_age_project"

sys.path.append(AGE_VIDEO_PROJECT)
cf = configparser.ConfigParser()


import ai_shorts 
from ai_shorts import ffmpeg_create_file

def __LINE__():
    stack_t = inspect.stack()
    ttt = inspect.getframeinfo(stack_t[1][0])
    return ttt.lineno

def __FUNC__():
    stack_t = inspect.stack()
    ttt = inspect.getframeinfo(stack_t[1][0])
    return ttt.function


def __FILE__():
    stack_t = inspect.stack()
    ttt = inspect.getframeinfo(stack_t[1][0])
    return ttt.filename






def get_all_mp4_file(input_dir, audio_dir, video_type, output_dir, total_mp4_file_list):
    #os.chdir(input_dir)
    files = os.listdir(input_dir)
    print(str(files))
 
    for filename in files:
        fa = os.path.splitext(filename)
        #print(fa[0],fa[1])
        if (fa[1] == '.mp4'):
            key = filename.split('_')
            if (len(key) >= 2):
                total_mp4_file_list.append(filename)

def find_a_new_film(total_mp4_file_list, done_file_prefix):
    print('find_a_new_film is begin...')
    flag = 0
    file_prefix = ''
    for file_it in total_mp4_file_list:
        flag = 0
        key = file_it.split('_')
        file_prefix = key[0]
        for done_it in done_file_prefix:
            if (done_it == file_prefix):
                flag = 1
                break;
        if (flag == 0):
            break;
    return flag, file_prefix 

def do_a_film(total_mp4_file_list, file_prefix_list, task_id):
    print('do_a_film is begin...', 'file_prefix:', len(file_prefix_list))

    video_input_dir = cf.get('beauty2_assembly_conf', 'video_input_dir') 
    audio_input_dir = cf.get('beauty2_assembly_conf', 'audio_input_dir')
    output_dir = cf.get('beauty2_assembly_conf', 'output_dir')
    video_type = cf.get('beauty2_assembly_conf', 'video_type')

    file_list = []
    for file_it in total_mp4_file_list:
        for pre_it in file_prefix_list:
            if(file_it.find(pre_it) != -1):
                file_list.append(file_it)
    if (len(file_list) > 0):
        ffmpeg_create_file(file_list, video_input_dir, audio_input_dir, output_dir, task_id)


def get_mp4_files_of_a_film(total_mp4_file_list, vid_num_of_film, task_id):
    print('get_mp4_files_of_a_film is begin...')
    done_file_prefix = []
    file_prefix_list = []
    flag = 0

    flag2 = 0
    while(flag2 == 0 and len(total_mp4_file_list) > 0):
        flag2,  file_prefix2 = find_a_new_film(total_mp4_file_list, done_file_prefix)

        for i in range(int(vid_num_of_film)):
            while(flag == 0 and len(total_mp4_file_list) > 0):
                flag,  file_prefix = find_a_new_film(total_mp4_file_list, done_file_prefix)
                print('flag:', flag,  ' file_prefix: ', file_prefix)
                if (flag == 0):
                    #do_a_film(total_mp4_file_list, file_prefix)
                    file_prefix_list.append(file_prefix)
                    done_file_prefix.append(file_prefix)
                    break
        do_a_film(total_mp4_file_list, file_prefix_list, task_id)
        file_prefix_list = []

def get_task_id_from_file(filename):
    print('filename: ', filename)
    task_id = filename.split('_')[1]
    return task_id

if __name__ == "__main__":

    log_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_assembly.log')
    logging.basicConfig(filename=log_file, filemode='a', level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info('age_video_assembly is running....')


    #cf = configparser.ConfigParser()
    conf_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_assembly.conf')
    cf.read(conf_file, encoding='utf-8')
    #cf.read('./age_video_assembly.conf', encoding='utf-8')
    video_input_dir = cf.get('beauty2_assembly_conf', 'video_input_dir') 
    audio_input_dir = cf.get('beauty2_assembly_conf', 'audio_input_dir')
    output_dir = cf.get('beauty2_assembly_conf', 'output_dir')
    video_type = cf.get('beauty2_assembly_conf', 'video_type')
    vid_num_of_film = cf.get('beauty2_assembly_conf', 'vid_num_of_film')
    assembly_mode = cf.get('beauty2_assembly_conf', 'assembly_mode')
    logging.info('system config: video_input_dir :%s', video_input_dir)
    logging.info('system config: audio_input_dir :%s', audio_input_dir)
    logging.info('system config: output_dir :%s', output_dir)
    logging.info('system config: video_type :%s', video_type)
    logging.info('system config: vid_num_of_film :%s', vid_num_of_film)
    logging.info('system config: assembly_mode :%s', assembly_mode)
    
    total_mp4_file_list = []
    get_all_mp4_file(video_input_dir, audio_input_dir, video_type, output_dir, total_mp4_file_list)
    logging.info('total mp4 file is :%s', len(total_mp4_file_list) )

    task_id = get_task_id_from_file(total_mp4_file_list[0])
    logging.info('task_id is:%s', task_id)

    get_mp4_files_of_a_film(total_mp4_file_list, vid_num_of_film, task_id )