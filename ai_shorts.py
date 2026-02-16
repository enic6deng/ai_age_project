

import ffmpeg
import subprocess
import inspect
import os
import numpy as np
import sys
import time
import random


from PIL import Image
import io
import cv2
import logging

input_video_1 = 'E:\\document\\ai_shorts\\video_dir\\hug_00001.mp4'
input_video_2 = 'E:\\document\\ai_shorts\\video_dir\\hug_00002.mp4'
input_video_3 = 'E:\\document\\ai_shorts\\video_dir\\hug_00003.mp4'
input_video_4 = 'E:\\document\\ai_shorts\\video_dir\\hug_00004.mp4'
input_mp3     = 'E:\\document\\ai_shorts\\video_dir\\back_groud.mp3'
output_video_1  = 'E:\\document\\ai_shorts\\video_dir\\bb.mp4'
output_video_2 = 'E:\\document\\ai_shorts\\video_dir\\bb.mp4'




sys.path.append('./')
print('the ai_shorts server is starting...')


#import age_video_assembly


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

def get_video_wh(filename, video_dir):
    print('get_video_wh is begin, filename:', filename)
    full_file_path = os.path.join(video_dir, filename)
    print('full_file_path:', full_file_path)
    flag = 0
    cap = cv2.VideoCapture(full_file_path)
    ret, frame = cap.read()
    if ret:
        img = Image.fromarray(frame)
        width, height = img.size
        if width < height :
            flag = 1
        print(f"Width: {width}, Height: {height}")
    cap.release()
    return flag

#ffmpeg -f concat -safe 0  -i videos_to_join.txt -c copy -y concat.mp4
#ffmpeg -f concat -safe 0  -i mylist.txt -c:v libx264 -preset slow -crf 22 -c:a aac -b:a 128k output.mp4
def merge_videos_with_ffmpeg(input_list_file, output_file):
    command = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0', 
            '-i', input_list_file,
            '-c', 'copy',
            '-y', output_file
    ]
    # command = [
    #          'ffmpeg',
    #          '-f', 'concat',
    #          '-safe', '0', 
    #          '-i', input_list_file,
    #          '-c', 'v libx264',
    #          '-preset', 'slow',
    #          '-crf', '20',
    #          '-y', output_file
    # ]
    try:
        print(f'command: {command}')
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"The video merge was successful, and the output file is:{output_file}")
        print(f"FFmpeg out put :\n{result.stdout}")
    except subprocess.CalledProcessError as e:
        print(f"Video merge failed: \n{e.stderr}")
    except FileNotFoundError:
        print("error")



#ffmpeg -i ./video_dir/hug_00001.mp4 -i ./video_dir/back_groud.mp3 -vcodec copy -acodec copy  -y new.mp4
def merge_videos_audio_ffmpeg(input_video_file, input_audio_file, output_file):
    command = [
            'ffmpeg',
            '-i', input_video_file,
            '-i', input_audio_file,
            '-vcodec', 'copy',
            '-acodec', 'copy',
            '-y', output_file
    ]
    try:
        print(f'command: {command}')
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"merge_videos_audio_ffmpeg: The video merge was successful, and the output file is:{output_file}")
        print(f"FFmpeg out put :\n{result.stdout}")
    except subprocess.CalledProcessError as e:
        print(f"Video merge failed: \n{e.stderr}")
    except FileNotFoundError:
        print("error")

#ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 -i .\merged_video.mp4
def get_video_duration(input_video_file ):
    command = [
            'ffprobe',
            '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            '-i', input_video_file
    ]
    try:
        print(f'command: {command}')
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"get_video_duration: The video merge was successful, and the input file is:{input_video_file}")
        #print(f"FFmpeg out put :{result.stdout}\n")
        print(f"result :{result}")
        file_duration = result.stdout.split('.', 1)
        print(f"get_video_duration: duration :{result.stdout}")
        return int(file_duration[0])
    except subprocess.CalledProcessError as e:
        print(f"Video merge failed: \n{e.stderr}")
    except FileNotFoundError:
        print("error")

#ffmpeg.exe -i audio1.mp3 -ss 00:00:00 -t 00:05:00 audio_new.mp3
def capture_audio_ffmpeg(input_audio_file,out_file_duration, output_file):
    minite = int(out_file_duration / 60)
    second = out_file_duration % 60
    str_duration = '00:{}:{}'.format(minite, second)
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','str_duration: ', str_duration)
    command = [
            'ffmpeg',
            '-i', input_audio_file,
            '-ss', '00:00:00',
            '-t', str_duration,
            '-y', output_file
    ]
    try:
        print(f'command: {command}')
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"capture_audio_ffmpeg: capture audio successful, and the output file is:{output_file}")
        print(f"FFmpeg out put :\n{result.stdout}")
    except subprocess.CalledProcessError as e:
        print(f"Video merge failed: \n{e.stderr}")
    except FileNotFoundError:
        print("error")



#ffmpeg -i out_2.mp4 -i ./video_dir/watermark_001.png -filter_complex "overlay=10:10"  -y out_3.mp4
def add_watermark(input_video_file, input_watermark, output_file):
    command = [
            'ffmpeg',
            '-i', input_video_file,
            '-i', input_watermark,
            '-filter_complex', '\"overlay=10:10\"',
            '-y', output_file
    ]
    try:
        print(f'command: {command}')
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"add_watermark: The video  add watermark is successful, and the input file is:{input_video_file}")
        print(f"FFmpeg out put :{result.stdout}")
    except subprocess.CalledProcessError as e:
        print(f"Video merge failed: \n{e.stderr}")
    except FileNotFoundError:
        print("error")


def get_a_mp3_from_data(audio_dir):
    files = os.listdir(audio_dir)
    #print(str(files))
 
    mp3_list = []
    for filename in files:
        fa = os.path.splitext(filename)
        if (fa[1] == '.mp3'):
            mp3_list.append(filename)
            #print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','filename: ', filename)

    if ( len(mp3_list) > 0 ):
        #file_extend = int(time.strftime("%H%M%S", time.localtime()) )
        file_extend = random.randint(1, len(mp3_list) )
        second = file_extend % len(mp3_list)
        return  audio_dir + '\\'+mp3_list[second]
    else:
        return 'error'

def ffmpeg_change_fps(in_file, out_file):
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','in_file: ', in_file)
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','out_file: ', out_file)
    command = [
            'ffmpeg',
            '-i', in_file,
            '-r', '20',
            '-y', out_file
    ]
    try:
        print(f'command: {command}')
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"ffmpeg_change_fps: ffmpeg_change_fps is successful, and the input file is:{in_file}")
        print(f"FFmpeg out put :{result.stdout}")
    except subprocess.CalledProcessError as e:
        print(f"Video merge failed: \n{e.stderr}")
    except FileNotFoundError:
        print("error")


def ffmpeg_recode_video_audio(in_file, out_file, video_type):
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','in_file: ', in_file)
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','out_file: ', out_file)
    fen = '1248x704'
    if video_type == 1 :
        fen =  '704x1248'
    command = [
            'ffmpeg',
            '-i', in_file,
            '-vcodec', 'libx264',
            '-r', '20',
            '-s', fen,
            '-b:v', '996k',
            '-y', out_file
    ]
    try:
        print(f'command: {command}')
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"ffmpeg_recode_video_audio: ffmpeg_recode_video_audio is successful, and the input file is:{in_file}")
        print(f"FFmpeg out put :{result.stdout}")
    except subprocess.CalledProcessError as e:
        print(f"Video merge failed: \n{e.stderr}")
    except FileNotFoundError:
        print("error")


#ffmpeg -i video_audio_115812.mp4 -vcodec libx264 -r 20 -s 1248x720 -b:v 996k -c:a aac -b:a 128k  -y  output2.mp4   
#ffmpeg -i E:\data_b\video_output\beauty\0809_indoor\001\src1\bak\b03_jm_.mp4   -r 20 E:\data_b\video_output\beauty\0809_indoor\001\src1\b03_jm_new.mp4
#ffmpeg -i E:\data_b\video_output\beauty\0809_indoor\001\src1\bak\b02_jm_001.mp4 -vf scale=832:480 -r 20 E:\data_b\video_output\beauty\0809_indoor\001\src1\b02_jm_001_new.mp4
#ffmpeg -i input.mp4 -vf scale=1280:720 -r 20 output_720p.mp4
#ffmpeg.input(input_video_1, format = 'mp4', vcodec = 'libx264').output(output_video, vcode = 'libx264', acodec='aac').run()
#ffmpeg.input(input_video_2).audio.addinput(ffmpeg.input(input_mp3)).output(out_video_2).run()

def ffmpeg_create_file(file_list_of_5_lens, input_dir, audio_dir, output_dir, task_id):
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','fmpeg_create_file is starting ...')
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','input_dir: ', input_dir)
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','audio_dir: ', audio_dir)
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','output_dir: ', output_dir)
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','task_id: ', task_id)

    file_extend = time.strftime("%H%M%S", time.localtime()) 
   
    output_dir_tmp = output_dir + '\\tmp'
    file_name = output_dir_tmp + '\\' + 'video_list_file_{}.txt'.format(file_extend)
    output_file = output_dir_tmp + '\\' +  'video_only_{}.mp4'.format(file_extend)
    output_file_2 = output_dir_tmp + '\\' +  'video_audio_{}.mp4'.format(file_extend)
    output_file_recode = output_dir + '\\' +  'b_{}_{}.mp4'.format(task_id, file_extend)
    mp3_file_new = output_dir_tmp + '\\' +  'back_groud_{}.mp3'.format(file_extend)
    mp3_file = get_a_mp3_from_data(audio_dir)
    
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','output_file: ', output_file)
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','mp3_file_2: ', mp3_file)

    video_type = get_video_wh(file_list_of_5_lens[0], input_dir)
    try:
        video_list_file = open(file_name,"w")
        print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','created a file:', file_name)
        for file_1 in file_list_of_5_lens:
            print(__FUNC__(), 'line:', __LINE__(), ' INFO: ', "last file_list_of_5_lens:", file_1) 
            line2 = "file \'" + input_dir + "\\" + file_1 + "\'\r\n"
            video_list_file.writelines(line2)
        video_list_file.close()

        merge_videos_with_ffmpeg(file_name, output_file)
        out_file_duration = get_video_duration(output_file)
        print(__FUNC__(), 'line:', __LINE__(), ' INFO: ', "out_file_duration:", out_file_duration)
        capture_audio_ffmpeg(mp3_file, out_file_duration, mp3_file_new)
        merge_videos_audio_ffmpeg(output_file, mp3_file_new, output_file_2)
        ffmpeg_recode_video_audio(output_file_2,  output_file_recode, video_type)
    except Exception as e:
        print(f"create file error: {e}")
    time.sleep(1)
    print(__FUNC__(), 'line:', __LINE__(), ' INFO: ','fmpeg_create_file is ended ...')





'''
#if __name__ == "__main__":
    list_file = 'videos_to_join.txt'
    output_video = 'merged_video.mp4'
    #merge_videos_with_ffmpeg(list_file, output_video)

    input_video_file = output_video
    input_audio_file = './video_dir/back_groud.mp3'
    out_2 = 'out_2.mp4'
    merge_videos_audio_ffmpeg(input_video_file,input_audio_file, out_2)

    out_3 = 'out_3.mp4'
    add_watermark(out_2, './video_dir/watermark_001.png',  out_3)


    #out_file_duration = get_video_duration(out_2)
    out_file_duration2 = get_video_duration(output_video)
    #print('out_2 file duration:', out_file_duration)
    print('merged_video.mp4 file duration:', out_file_duration2)

'''