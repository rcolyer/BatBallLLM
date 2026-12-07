#!/usr/bin/env -S runvenv python3

import json_pack as jp
import sys
import re

if len(sys.argv) < 2:
  print(sys.argv[0], '<input.txt>')
  sys.exit(-1)

with open(sys.argv[1], 'r') as fr:
  lines = fr.readlines()

def BuildData(lines, data, line_index=0, cur_tag=None):
  inside = None
  line_index -= 1
  while line_index < len(lines)-1:
    line_index += 1
    line = lines[line_index]
    line = line.replace('\xa0', ' ').replace('\u2019', "'").replace('\u2013', '--')
    if line.startswith('[Start of '):
      tag = line.strip()[10:-1]
      print(f'Recursing into {tag}')
      subdata, line_index = BuildData(lines, [], line_index+1, tag)
      data.append({'section':tag, 'content':subdata})
      continue
    elif line.startswith('[End of '):
      tag = line.strip()[8:-1]
      print(f'Recursing out of {tag}')
      if tag != cur_tag:
        raise ValueError(f'line {line_index}, open {cur_tag} != closing {tag}')
      return data, line_index
    groups = re.match(r'^\[([\w\d_\s:\(\),]+)\]\s*(.*?)\s*$', line)
    if groups:
      if groups[1].startswith('Answer:'):
        if inside != 'question' and inside != 'instructions':
          raise ValueError(f'line {line_index} answer outside of question or instructions')
        data[-1]['answer'] = groups[1][7:].strip()
      elif 'Inst' in groups[1] or 'consent' in groups[1] or 'Disclaimer' in groups[1]:
        data.append({'instruction':groups[1], 'content':f'{groups[2]}\n'})
        inside = 'instructions'
      else:
        data.append({'question':groups[1], 'content':f'{groups[2]}\n', 'answer':''})
        inside = 'question'
    else:
      if inside == 'instructions':
        data[-1]['content'] += line
      elif inside == 'question':
        data[-1]['content'] += line
      else:
        data.append(line)
        #raise ValueError(f'line {line_index} Not in instructions or question')
  return data, line_index

data, _ = BuildData(lines, [])

jp.JSSave('survey.json', data)

