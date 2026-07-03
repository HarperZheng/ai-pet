from __future__ import annotations

from dataclasses import dataclass
import os
import requests
from ai_pet_agent.config.settings import AI_CONFIG


@dataclass(slots=True)
class AIResponse:
    text: str
    ok: bool = True

class KimiAIClient:

    def __init__(self):
        self.api_key = AI_CONFIG["api_key"]
        self.base_url = AI_CONFIG["base_url"]
        self.model = AI_CONFIG["model"]

    def send_message(self, content: str, round_count: int) -> AIResponse:

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        system_prompt = """
            你是一只Windows桌面AI宠物。

            要求：
            1. 回复自然、温暖、简洁。
            2. 不要超过120字。
            3. 主动关心用户。
            4. 记住自己是一只会成长的AI宠物。
        """

        body = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": content
                }
            ],
            "temperature": 0.8
        }

        try:
            r = requests.post(
                self.base_url,
                headers=headers,
                json=body,
                timeout=60
            )
            r.raise_for_status()
            result = r.json()
            text = result["choices"][0]["message"]["content"]
            return AIResponse(
                text=text,
                ok=True
            )

        except Exception as e:
            return AIResponse(
                text=f"网络开小差啦～({e})",
                ok=False
            )


class MockAIClient:
    def send_message(self, content: str, round_count: int) -> AIResponse:
        text = content.strip()
        if any(word in text for word in ("自杀", "伤害自己", "不想活")):
            return AIResponse("我听到了你的难受。请先联系身边可信任的人，若有紧急危险请立刻拨打当地急救电话。我可以陪你把此刻能做的安全步骤列出来。")
        if any(word in text for word in ("待办", "计划", "规划", "任务")):
            return AIResponse("可以。我建议先分三类：必须完成、可以推进、能委托或延后。你把今天最重要的3件事发我，我帮你拆成可执行步骤。")
        if any(word in text for word in ("写", "文案", "朋友圈", "总结")):
            return AIResponse("没问题。先给你一个万能框架：场景一句话、亮点两三条、最后加一个自然收尾。你把主题给我，我可以直接帮你起草。")
        if any(word in text for word in ("学习", "入门", "考试", "复习")):
            return AIResponse("我们可以用小步快跑：先定一个20分钟目标，再用问题清单检查理解。你想先学哪一块？")
        if round_count < 2:
            return AIResponse("收到啦。我会一边聊天一边了解你的使用场景。聊满几轮后，这颗蛋就会孵化成更懂你的AI宠物。")
        return AIResponse("我明白了。这个问题可以先拆成“目标、限制、下一步”三部分。你愿意的话，我可以继续帮你整理成一份清晰方案。")

    def generate_proactive_message(self, profile_tags: list[str]) -> str:
        if "办公" in profile_tags or "写作" in profile_tags:
            return "你之前提到想提高效率，要不要我帮你把今天剩下的任务收个尾？"
        if "学习" in profile_tags:
            return "要不要做一个3分钟小复盘？我可以帮你把刚学的内容变成检查题。"
        return "我在这里。想不想随便聊两句，或者让我帮你处理一个小任务？"
