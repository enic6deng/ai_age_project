# coding=utf-8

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
import logging  

from PIL import Image


AUTO_DIR = "D:\\data_center\\video_out\\auto"
AUTO_DOING_DIR = "D:\\data_center\\video_out\\auto_doing"
AUTO_DONE_DIR = "D:\\data_center\\video_out\\auto_done"
AUTO_SFEF_DIR = "D:\\data_center\\video_out\\auto_sfef"
#AGE_VIDEO_PROJECT = "D:\\data_center\\ai_age_project"
AGE_VIDEO_PROJECT = "D:\\data_center\\ai_age_project"


sys.path.append(AGE_VIDEO_PROJECT)
cf = configparser.ConfigParser()


def get_file_list(do_file_dir, input_file_list):
    print('get_file_list is begin... ')
    files = os.listdir(do_file_dir)
    print(str(files))
 
    for filename in files:
        fa = os.path.splitext(filename)
        #print(fa[0],fa[1])
        if (fa[1] == '.png'):
            input_file_list.append(filename)
           
    print('file list:', input_file_list)



def queue_prompt_file(workflow_json_str, prompt_it, file_no, Character, Attire, png_it, film_no, img_type, duration_shot):
    logging.info('queue_prompt_file is beging,  file_no:%s',  file_no )
    #print('queue_prompt_file is beging,  workflow_json_str:{}'.format( workflow_json_str) )
    prompt = json.loads(workflow_json_str)
  
    logging.info('aaaaaaaaa')
 
    prompt_detail_str = prompt_it
    print(prompt_detail_str)
    if duration_shot == '10s':
        prompt["89"]["inputs"]["text"] = prompt_detail_str

    prompt["6"]["inputs"]["text"] = prompt_detail_str
    prompt["62"]["inputs"]["image"] = png_it

    if img_type == 1:
        prompt["63"]["inputs"]["width"] = 480
        prompt["63"]["inputs"]["height"] = 832

    task_id = png_it.split('_')[1]
    file_prefix = png_it.split('_')[1] +'_'+ film_no
    prompt["79"]["inputs"]["filename_prefix"] = task_id + '\\' + 'b_' + file_prefix
    if duration_shot == '10s':
        prompt["86"]["inputs"]["filename_prefix"] = task_id + '\\' + 'b_' + file_prefix
    logging.info('file_prefix: %s', file_prefix)
    #logging.info('prompt..: %s', prompt)
    p = {"prompt": prompt}
    data = json.dumps(p).encode('utf-8')
    #print('ccccccc')
    req =  request.Request("http://127.0.0.1:8188/prompt", data=data)
    request.urlopen(req)
    logging.info('queue_prompt_file is end')




def read_prompt_from_file(prompt_file, Character, Attire, prompt_list):
    logging.info( 'read_prompt_from_file begining...' )
    with open(prompt_file,"r", encoding='utf-8') as f: 
        line = f.readline().encode('utf-8', errors='ignore')
        while line:
            line = str(line).replace('\\u200b', '')
            line = str(line).replace('\\xe2\\x80\\x8b\\n\'', '')
            line = str(line).replace('\\xe2\\x80\\x94', '-')
            line = str(line)
            #logging.info('the line is :%s', line)
            pos = line.find('Attire:')
            if (pos != -1):
                Attire.append( line)
            pos = line.find('Character:')
            if ( pos != -1):
                Character.append(line)
            pos = line.find('Action:')
            if (pos != -1):
                prompt_list.append(line[pos+8:])
            line = f.readline().encode('utf-8', errors='ignore')
            
    logging.info('len of prompt_list is :%d', len(prompt_list))
    return prompt_list

def craete_pics(Character, Attire, prompt_list, workflow_template_file, input_file_list, assembly_mode):
    logging.info( 'craete_pics begining..., assembly_mode:', assembly_mode )
    
    try:
        logging.info('open a workflow file: %s', workflow_template_file)
        workflow = open(workflow_template_file,"r", encoding='utf-8')
        file_no = int(cf.get('beauty2_conf', 'file_no_init'))
        file_no_init = file_no
        workflow_json_str =  workflow.read()
        logging.info( 'workflow_json_str:',  workflow_json_str)

        for png_it in input_file_list:
            file1 = png_file_path + '\\' +png_it
            file2 = comfyui_input_dir 
            shutil.copy(file1, file2)
            prompt_no = int(png_it.split('_')[2])
            if assembly_mode == "shot":
                film_no = png_it.split('_')[2]
            else:
                film_no = png_it.split('_')[3]

            image = Image.open(file1)
            width, height = image.size
            img_type = 0
            if height > width :
                img_type = 1
            duration_shot = '5s'
            if workflow_template_file.find("video_wan2_2_14B_i2v_comm_2v.json") >= 0:
                duration_shot = '10s'            
            logging.info('file_name:%s,   prompt no: %s, file_no:%s, width:%d, heght:%d ,duration_shot:%s', file1, prompt_no, file_no, width, height, duration_shot)
            prompt_it = prompt_list[prompt_no - file_no_init]
            queue_prompt_file(workflow_json_str, prompt_it, file_no, Character, Attire, png_it, film_no, img_type, duration_shot)
            file_no += 1

        # for prompt_it in prompt_list:
        #     queue_prompt_file(workflow_json_str, prompt_it, file_no, Character, Attire)
        #     file_no += 1

    except Exception as e:
        logging.info(f"read file error: {e}")

    workflow.close()

def get_assembly_mode(png_full_path):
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
        ret = cf_sfef.get('assembly_conf', 'assembly_mode')
    except Exception as e:
        logging.info(f"read file error: {e}")
    return ret

if __name__ == "__main__": 

    conf_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_main.conf')
    cf.read(conf_file, encoding='utf-8')

    log_file = os.path.join(AGE_VIDEO_PROJECT, 'age_video_main.log')
    logging.basicConfig(filename=log_file, filemode='a', level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info('age_video_main is running....')

    #cf = configparser.ConfigParser()
    #cf.read('./age_video_main.conf', encoding='utf-8')

    prompt_file = cf.get('beauty2_conf', 'prompt_file') 
    workflow_template_file = cf.get('beauty2_conf', 'workflow_template_file')
    comfyui_input_dir = cf.get('beauty2_conf', 'comfyui_input_dir')
    video_type = cf.get('beauty2_conf', 'video_type')
    file_no_init = cf.get('beauty2_conf', 'file_no_init')
    png_file_path = cf.get('beauty2_conf', 'png_file_path')
    logging.info('system config: prompt_file %s ', prompt_file)
    logging.info('system config: workflow_template_file %s ', workflow_template_file)
    logging.info('system config: comfyui_input_dir %s ', comfyui_input_dir)
    logging.info('system config: video_type %s ', video_type)
    logging.info('system config: file_no_init %s ', file_no_init)
    logging.info('system config: png_file_path  %s', png_file_path)
    logging.info('system config: default encoding  %s', sys.getdefaultencoding())


    Character  = []
    Attire = []
    prompt_list = []
    read_prompt_from_file(prompt_file, Character, Attire, prompt_list)
    logging.info('Character:%s, Attire:%s', Character[0], Attire[0])
    for prompt in prompt_list:
        print(prompt)
        #logging.info('prompt:%s', prompt)

    input_file_list= []
    get_file_list(png_file_path, input_file_list)

    assembly_mode = get_assembly_mode(png_file_path)

    craete_pics(Character, Attire, prompt_list, workflow_template_file, input_file_list, assembly_mode)
    #do_workflow_info_fast(args.work_flow_file,  args.input_dir, args.video_type, args.comfyui_input_dir)