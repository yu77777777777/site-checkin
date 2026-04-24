#!/usr/bin/env python3
"""Remove AI assistant sections from checkin/index.vue"""

import re

with open('index.vue', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Remove AI test section from template
content = re.sub(
    r'\s*<!-- AI 助手测试入口 -->\s*<view class="ai-test-section">\s*<button class="ai-test-btn"[^>]*>.*?</button>\s*</view>\s*',
    '\n        ',
    content,
    flags=re.DOTALL
)

# 2. Remove AI reminder modal from template
content = re.sub(
    r'\s*<!-- AI 安全提醒弹窗 -->\s*<view class="ai-modal"[^>]*>.*?</view>\s*</view>\s*',
    '\n        ',
    content,
    flags=re.DOTALL
)

# 3. Remove AI chat modal from template
content = re.sub(
    r'\s*<!-- AI 对话测试弹窗 -->\s*<view class="ai-chat-modal"[^>]*>.*?</view>\s*</view>\s*',
    '\n    ',
    content,
    flags=re.DOTALL
)

# 4. Remove aiChat from import
content = re.sub(
    r'import \{ ([^}]+) \} from [\'"]@/api/request\.js[\'"]',
    lambda m: 'import { ' + ', '.join([x.strip() for x in m.group(1).split(',') if 'aiChat' not in x]) + " } from '@/api/request.js'",
    content
)

# 5. Remove AI data properties
content = re.sub(
    r',\s*showAiModal:\s*false[^,}]*,\s*aiReminder:\s*\'\'[^{]*,\s*showAiChatModal:\s*false[^{]*,\s*aiChatInput:\s*\'\'[^{]*,\s*aiChatMessages:\s*\[[^{]*,\s*aiChatLoading:\s*false',
    '',
    content
)

# 6. Remove AI methods
content = re.sub(
    r',\s*closeAiModal\(\)\s*\{[^}]+\},\s*openAiChatModal\(\)\s*\{[^}]+\},\s*closeAiChatModal\(\)\s*\{[^}]+\},\s*sendAiChat\(\)[^{]*\{[^}]+\}\s*\}',
    '',
    content,
    flags=re.DOTALL
)

# 7. Remove AI CSS sections
content = re.sub(
    r'/\* ========== AI 助手入口 ========== \*/\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?',
    '',
    content
)
content = re.sub(
    r'/\* ========== AI 安全提醒弹窗 ========== \*/\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?[^{]+\{[^}]+\}\n\n?',
    '',
    content
)
content = re.sub(
    r'/\* ========== AI 对话弹窗 ========== \*/\n\n?[^{]+\{[^}]+\}.*?</style>',
    '</style>',
    content,
    flags=re.DOTALL
)

with open('index.vue', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done")