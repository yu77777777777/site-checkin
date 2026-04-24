#!/usr/bin/env python3
"""Remove AI sections from checkin/index.vue"""

import re

with open('index.vue', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove AI template sections
patterns = [
    (r'\s*<!-- AI 助手测试入口 -->.*?</view>\s*', ''),
    (r'\s*<!-- AI 安全提醒弹窗 -->.*?</view>\s*</view>\s*', ''),
    (r'\s*<!-- AI 对话测试弹窗 -->.*?</view>\s*</view>\s*', ''),
]

for pattern, replacement in patterns:
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)

# Remove aiChat from import
content = re.sub(r', aiChat(?=\s)', '', content)

# Remove AI data properties
content = re.sub(
    r',\s*showAiModal:\s*false[^,}]*,\s*aiReminder:[^,}]*,\s*showAiChatModal:\s*false[^,}]*,\s*aiChatInput:[^,}]*,\s*aiChatMessages:\s*\[[^,}]*,\s*aiChatLoading:\s*false',
    '',
    content
)

# Remove AI methods
content = re.sub(
    r',\s*closeAiModal\(\)\s*\{[^}]+\},\s*openAiChatModal\(\)\s*\{[^}]+\},\s*closeAiChatModal\(\)\s*\{[^}]+\},\s*sendAiChat\(\)\s*\{[^}]+\}',
    '',
    content,
    flags=re.DOTALL
)

with open('index.vue', 'w', encoding='utf-8') as f:
    f.write(content)

print('Done')