s = open("make_ep3.py").read()
s = s.replace("vida_ep3b", "story_luna_padrinos")
a = s.index('T = {}\nT["luna"] = at("luna", 1)\nT["dejo"]')
b = s.index('T["coment"] = at("comenta")') + len('T["coment"] = at("comenta")')
s = s[:a] + "T = {}" + s[b:]
m = s.index('if __name__ == "__main__":')
s = s[:m] + open("story_new.py").read() + "\n\n" + s[m:]
open("make_story.py", "w").write(s)
