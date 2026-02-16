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

sys.path.append('./')
cf = configparser.ConfigParser()

task_id = 0

def get_task_id():
    task_id = int(time.strftime("%H%M%S", time.localtime()) )
    return task_id

def queue_prompt_file(workflow_json_str, prompt_it, file_no, Character, Attire):
    print('queue_prompt_file is beging,  file_no:{}'.format( file_no) )
    #print('queue_prompt_file is beging,  workflow_json_str:{}'.format( workflow_json_str) )
    prompt = json.loads(workflow_json_str)
  
    prompt["25"]["inputs"]["noise_seed"] = task_id
    #print('aaaaaaaaa')
    #prompt["6"]["inputs"]["text"] = "The two embraced each other, with charming smiles on their faces."
    prompt_detail_str = 'enic_airtress, The girl wearing only one white underwear on the lower body, '
    prompt_detail_str += Attire[0]
    prompt_detail_str += prompt_it
    print(prompt_detail_str)
    prompt["6"]["inputs"]["text"] = prompt_detail_str
    file_prefix = 'b' + str(task_id) + '_' + str(file_no)
    prompt["9"]["inputs"]["filename_prefix"] = file_prefix
    #print('bbbbbbb')
    p = {"prompt": prompt}
    data = json.dumps(p).encode('utf-8')
    #print('ccccccc')
    req =  request.Request("http://127.0.0.1:8188/prompt", data=data)
    request.urlopen(req)
    print('queue_prompt_file is end')




def read_prompt_from_file(prompt_file, Character, Attire, prompt_list):
    print( 'read_prompt_from_file begining...' )
    with open(prompt_file,"r", encoding='utf-8') as f:
        line = f.readline()
        #print('the file type is :', type(line))
        while line:
            #print(line)
            if (line.find('Attire:') != -1):
                Attire.append(line)
            if (line.find('Character:') != -1):
                Character.append(line)
            pos = line.find('Prompt:')
            if (pos != -1):
                prompt_list.append(line[pos+8:])
            line = f.readline()
            #prompt_list.append(line)
            #line = f.readline()
            #prompt_list.append(line)
        f.close()
    print('len of prompt_list is :', len(prompt_list))
    return prompt_list

def craete_pics(Character, Attire, prompt_list, workflow_template_file):
    print( 'craete_pics begining...' )

    workflow = open(workflow_template_file,"r", encoding='utf-8')
    print('INFO: ','open a workflow file:', workflow_template_file)
    try:
        file_no = int(cf.get('age_conf', 'file_no_init'))
        workflow_json_str =  workflow.read()
        for prompt_it in prompt_list:
            queue_prompt_file(workflow_json_str, prompt_it, file_no, Character, Attire)
            file_no += 1

    except Exception as e:
        print(f"read file error: {e}")

    workflow.close()



if __name__ == "__main__": 
    #cf = configparser.ConfigParser()
    cf.read('./age_pic_main.conf', encoding='utf-8')
    prompt_file = cf.get('age_conf', 'prompt_file') 
    workflow_template_file = cf.get('age_conf', 'workflow_template_file')
    comfyui_input_dir = cf.get('age_conf', 'comfyui_input_dir')
    video_type = cf.get('age_conf', 'video_type')
    file_no_init = cf.get('age_conf', 'file_no_init')
    print('system config: prompt_file ', prompt_file)
    print('system config: workflow_template_file ', workflow_template_file)
    print('system config: comfyui_input_dir ', comfyui_input_dir)
    print('system config: video_type ', video_type)
    print('system config: file_no_init ', file_no_init)
    print('system config: default encoding ', sys.getdefaultencoding())

    task_id = get_task_id()

    print('system config: task_id ', task_id)

    Character  = []
    Attire = []
    prompt_list = []
    read_prompt_from_file(prompt_file, Character, Attire, prompt_list)
    print('Character:', Character[0],  '\n Attire: ', Attire[0])
    for prompt in prompt_list:
        print(prompt)

    craete_pics(Character, Attire, prompt_list, workflow_template_file)
    #do_workflow_info_fast(args.work_flow_file,  args.input_dir, args.video_type, args.comfyui_input_dir)