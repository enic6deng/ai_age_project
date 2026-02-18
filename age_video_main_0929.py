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



def queue_prompt_file(workflow_json_str, prompt_it, file_no, Character, Attire, png_it, film_no, img_type):
    logging.info('queue_prompt_file is beging,  file_no:%s',  file_no )
    #print('queue_prompt_file is beging,  workflow_json_str:{}'.format( workflow_json_str) )
    prompt = json.loads(workflow_json_str)
  
    logging.info('aaaaaaaaa')
 
    prompt_detail_str = prompt_it
    print(prompt_detail_str)
    prompt["6"]["inputs"]["text"] = prompt_detail_str
    prompt["62"]["inputs"]["image"] = png_it

    if img_type == 1:
        prompt["63"]["inputs"]["width"] = 480
        prompt["63"]["inputs"]["height"] = 832

    task_id = png_it.split('_')[1]
    file_prefix = png_it.split('_')[1] +'_'+ film_no
    prompt["79"]["inputs"]["filename_prefix"] = task_id + '\\' + 'b_' + file_prefix
    print('file_prefix:', file_prefix)
    p = {"prompt": prompt}
    data = json.dumps(p).encode('utf-8')
    #print('ccccccc')
    req =  request.Request("http://127.0.0.1:8188/prompt", data=data)
    request.urlopen(req)
    logging.info('queue_prompt_file is end')




def read_prompt_from_file(prompt_file, Character, Attire, prompt_list):
    print( 'read_prompt_from_file begining...' )
    with open(prompt_file,"r", encoding='gbk', errors='ignore') as f:
        
        line = f.readline()
        #print('the file type is :', type(line))
        while line:
            #print(line)
            if (line.find('Attire:') != -1):
                Attire.append(line)
            if (line.find('Character:') != -1):
                Character.append(line)
            pos = line.find('Action:')
            if (pos != -1):
                prompt_list.append(line[pos+8:])
            line = f.readline()
            #prompt_list.append(line)
            #line = f.readline()
            #prompt_list.append(line)
    print('len of prompt_list is :', len(prompt_list))
    return prompt_list

def craete_pics(Character, Attire, prompt_list, workflow_template_file, input_file_list):
    logging.info( 'craete_pics begining...' )

    
    try:
        logging.info('open a workflow file: %s', workflow_template_file)
        workflow = open(workflow_template_file,"r", encoding='utf-8')
        file_no = int(cf.get('beauty2_conf', 'file_no_init'))
        file_no_init = file_no
        workflow_json_str =  workflow.read()

        for png_it in input_file_list:
            file1 = png_file_path + '\\' +png_it
            file2 = comfyui_input_dir 
            shutil.copy(file1, file2)
            prompt_no = int(png_it.split('_')[2])
            film_no = png_it.split('_')[3]

            image = Image.open(file1)
            width, height = image.size
            img_type = 0
            if height > width :
                img_type = 1
            logging.info('file_name:%s,   prompt no: %s, file_no:%s, width:%d, heght:%d ', file1, prompt_no, file_no, width, height)
            prompt_it = prompt_list[prompt_no - file_no_init]
            queue_prompt_file(workflow_json_str, prompt_it, file_no, Character, Attire, png_it, film_no, img_type)
            file_no += 1

        # for prompt_it in prompt_list:
        #     queue_prompt_file(workflow_json_str, prompt_it, file_no, Character, Attire)
        #     file_no += 1

    except Exception as e:
        logging.info(f"read file error: {e}")

    workflow.close()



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
        #prompt.replace('\\u200b', '')
        print(prompt)

    input_file_list= []
    get_file_list(png_file_path, input_file_list)

    craete_pics(Character, Attire, prompt_list, workflow_template_file, input_file_list)
    #do_workflow_info_fast(args.work_flow_file,  args.input_dir, args.video_type, args.comfyui_input_dir)