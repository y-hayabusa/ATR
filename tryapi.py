#!/usr/bin/env python

import openai

res = openai.chat.completions.create(
   model="gpt-4o-mini",
   messages=[
       {
           "role": "system",
           "content": "日本語で返答してください。"
       },
       {
           "role": "user",
           "content": "What is AI?"
       },
   ],
)
print(res)
print(res.choices[0].message.content)
