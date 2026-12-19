import json
import os
import sys

def _get_memory_path() -> str:
    # Находит папку рядом с .exe или скриптом
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "jarvis_memory.json")

def load_facts() -> list[str]:
    path = _get_memory_path()
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_fact(fact: str):
    fact = fact.strip()
    if not fact:
        return
    facts = load_facts()
    if fact not in facts:
        facts.append(fact)
        # Храним до 30 важных фактов
        if len(facts) > 30:
            facts.pop(0)
        try:
            with open(_get_memory_path(), "w", encoding="utf-8") as f:
                json.dump(facts, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
