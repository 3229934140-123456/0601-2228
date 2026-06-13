import json
import os
import random
import time
import copy
import sys

SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maze_saves")
RANK_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maze_rank.json")

DIRECTIONS = {
    "n": "north", "s": "south", "e": "east", "w": "west",
    "north": "north", "south": "south", "east": "east", "west": "west"
}
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}

ROOM_TEMPLATES = [
    {
        "name": "回音走廊",
        "desc": "你的脚步声在狭长的走廊中回荡，墙壁上刻满了模糊的符文，空气中弥漫着古老的尘埃气味。走廊尽头似乎有微弱的光芒。",
    },
    {
        "name": "水晶洞窟",
        "desc": "洞窟中布满了闪烁的水晶，折射出七彩的光芒。地面湿润，水滴从顶部不断滴落，发出清脆的声响。",
    },
    {
        "name": "暗影图书馆",
        "desc": "书架从地面延伸到高不可见的天花板，上面堆满了落灰的典籍。一本翻开的书在角落里发出幽蓝的光。",
    },
    {
        "name": "齿轮密室",
        "desc": "巨大的铜质齿轮在墙壁中缓缓转动，蒸汽从管道接缝处喷出。房间中央有一个复杂的机械装置。",
    },
    {
        "name": "镜之大殿",
        "desc": "四面墙壁都是镜子，无数个你的倒影延伸到远方。某些镜子中的倒影似乎在动……",
    },
    {
        "name": "藤蔓花园",
        "desc": "茂密的藤蔓爬满了整个房间，彩色的花朵在黑暗中散发荧光。空气中充满甜腻的花香。",
    },
    {
        "name": "星象观测台",
        "desc": "穹顶上投影着缓缓旋转的星图，古老的星盘装置位于房间中央。星星的排列似乎隐藏着某种规律。",
    },
    {
        "name": "炼金实验室",
        "desc": "瓶瓶罐罐排列在架子上，彩色的液体在玻璃容器中翻涌。实验台上散落着配方残页。",
    },
    {
        "name": "遗忘祭坛",
        "desc": "古老的石质祭坛上刻满了神秘的纹路，祭坛中央的凹槽似乎缺少了什么。周围的空气异常冰冷。",
    },
    {
        "name": "迷雾通道",
        "desc": "浓重的白雾笼罩着一切，你几乎看不清前方三步的距离。偶尔有一阵风将雾气吹散，露出模糊的轮廓。",
    },
    {
        "name": "时钟塔楼",
        "desc": "巨大的钟摆在头顶摆动，滴答声在空旷的塔楼中回响。墙上的数百个时钟显示着不同的时间。",
    },
    {
        "name": "深渊之桥",
        "desc": "一座狭窄的石桥横跨无底的深渊，两侧没有栏杆。风从深渊中呼啸而上，吹得你站立不稳。",
    },
    {
        "name": "符文之门",
        "desc": "一扇刻满发光符文的巨大石门矗立在你面前。符文按照某种规律闪烁，似乎需要正确的触发顺序。",
    },
    {
        "name": "沉船残骸",
        "desc": "一艘古老的木船不知何故出现在这个室内空间。船身覆满藤壶，桅杆折断，但船长室似乎还能打开。",
    },
    {
        "name": "冰霜庭院",
        "desc": "精致的冰雕散布在庭院各处，地面上覆盖着薄冰。呼出的每一口气都化作白雾，冰面下似乎有什么在流动。",
    },
    {
        "name": "熔岩洞穴",
        "desc": "炽热的岩浆在地板裂缝中流淌，空气灼热难耐。一座石桥横跨岩浆河，通向对面的平台。",
    },
    {
        "name": "幻音长廊",
        "desc": "走廊中回荡着若有若无的旋律，似乎有人在你耳边低语。声音时远时近，让人难以分辨方向。",
    },
    {
        "name": "机关回廊",
        "desc": "地面上布满了压力板，墙壁上有箭矢孔。你需要小心地选择每一步，否则可能触发陷阱。",
    },
]

ITEM_TEMPLATES = [
    {"name": "锈蚀钥匙", "desc": "一把锈迹斑斑的钥匙，手柄处刻着月牙标记。", "type": "key"},
    {"name": "水晶碎片", "desc": "一块散发淡蓝色光芒的水晶碎片，触感冰凉。", "type": "gem"},
    {"name": "古旧卷轴", "desc": "泛黄的卷轴上写着难以辨认的古文字。", "type": "scroll"},
    {"name": "铜质齿轮", "desc": "一个精密的铜质齿轮，边缘有独特的齿痕。", "type": "mechanical"},
    {"name": "荧光蘑菇", "desc": "一株散发绿色荧光的蘑菇，似乎有某种特殊用途。", "type": "reagent"},
    {"name": "星图残片", "desc": "记录着部分星座位置的星图碎片。", "type": "scroll"},
    {"name": "炼金药水", "desc": "一瓶暗红色液体，瓶身标签写着'通灵之眼'。", "type": "potion"},
    {"name": "石质符印", "desc": "刻有古代符文的石质印章，沉甸甸的。", "type": "key"},
    {"name": "银色羽毛", "desc": "一根散发银光的羽毛，握在手中会感到温暖。", "type": "reagent"},
    {"name": "时光沙漏", "desc": "沙漏中的沙子向上流动，违背常理。", "type": "artifact"},
    {"name": "迷雾灯笼", "desc": "一盏可以驱散迷雾的灯笼，但里面的蜡烛快要燃尽。", "type": "tool"},
    {"name": "冰霜之冠", "desc": "用永不融化的冰制成的冠冕，戴上后能感知冰的流动。", "type": "artifact"},
    {"name": "火蜥蜴鳞片", "desc": "来自火蜥蜴的鳞片，触之温热，能抵御火焰。", "type": "reagent"},
    {"name": "船长的罗盘", "desc": "一个总是指向特定方向的古老罗盘，而非北方。", "type": "tool"},
    {"name": "半截木棍", "desc": "一根断裂的木棍，另一截不知在哪里。", "type": "material"},
    {"name": "另一半木棍", "desc": "断裂木棍的另一半，断口处完美契合。", "type": "material"},
]

COMBINATION_RECIPES = [
    {"items": ["半截木棍", "另一半木棍"], "result": "完整的法杖", "result_desc": "修复后的法杖，杖端散发着柔和的白光，似乎蕴含着强大的魔力。", "result_type": "artifact"},
    {"items": ["荧光蘑菇", "炼金药水"], "result": "强效显影剂", "result_desc": "混合后的液体发出耀眼的光芒，可以揭示隐藏的事物。", "result_type": "potion"},
    {"items": ["银色羽毛", "石质符印"], "result": "封印之翼", "result_desc": "符印嵌入羽毛后形成的神秘物品，散发着强大的封印力量。", "result_type": "artifact"},
    {"items": ["火蜥蜴鳞片", "冰霜之冠"], "result": "元素之冠", "result_desc": "冰与火的完美融合，戴上后能掌控元素的平衡。", "result_type": "artifact"},
]

RIDDLES = [
    {"q": "我有城市却没有房屋，有森林却没有树木，有河流却没有水。我是什么？", "a": "地图"},
    {"q": "越洗越脏的是什么？", "a": "水"},
    {"q": "什么东西你能在不打破它的情况下，把它切成两半？", "a": "光"},
    {"q": "我没有翅膀，却能在风中飞翔；我没有眼睛，却总能找到方向。我是什么？", "a": "种子"},
    {"q": "白天一起玩，夜里一块眠，到老不分散，人间好姻缘。（打一字）", "a": "好"},
    {"q": "生在水中，就怕水冲，一到水里，无影无踪。（打一物）", "a": "盐"},
    {"q": "千条线，万条线，掉到水里看不见。（打一自然现象）", "a": "雨"},
    {"q": "小小一根棍，把门关得紧，外人进不来，自己出不去。（打一物）", "a": "门栓"},
    {"q": "什么门永远关不上？", "a": "球门"},
    {"q": "兄弟三人齐赶路，长短粗细各不同，高的走在最前面，矮的跟在最后面。（打一物）", "a": "叉子"},
]

HINTS_POOL = [
    "仔细观察每个房间的描述，线索可能藏在文字之间。",
    "某些物品需要组合才能发挥效用，试试 combine 命令。",
    "隐藏房间通常与特定谜题或物品有关。",
    "记笔记是个好习惯，用 note 命令记录你发现的线索。",
    "地图上的问号标记表示可能存在隐藏通道。",
    "某些机关需要特定道具才能触发。",
    "不要忽略任何看似无用的物品。",
    "回头看看已经探索过的房间，也许会有新发现。",
    "某些谜题的答案与房间描述中的关键词有关。",
    "时间也会影响你的最终评分，但不要因此忽略了探索的乐趣。",
]


class Room:
    def __init__(self, room_id, name, desc):
        self.id = room_id
        self.name = name
        self.desc = desc
        self.exits = {}
        self.hidden_exits = {}
        self.items = []
        self.puzzles = []
        self.visited = False
        self.is_hidden = False
        self.reveal_condition = None

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "desc": self.desc,
            "exits": self.exits,
            "hidden_exits": self.hidden_exits,
            "items": self.items,
            "puzzles": [p.to_dict() for p in self.puzzles],
            "visited": self.visited,
            "is_hidden": self.is_hidden,
            "reveal_condition": self.reveal_condition,
        }

    @classmethod
    def from_dict(cls, d):
        room = cls(d["id"], d["name"], d["desc"])
        room.exits = d.get("exits", {})
        room.hidden_exits = d.get("hidden_exits", {})
        room.items = d.get("items", [])
        room.puzzles = [Puzzle.from_dict(p) for p in d.get("puzzles", [])]
        room.visited = d.get("visited", False)
        room.is_hidden = d.get("is_hidden", False)
        room.reveal_condition = d.get("reveal_condition", None)
        return room


class Puzzle:
    def __init__(self, ptype, question, answer, reward=None, required_item=None):
        self.ptype = ptype
        self.question = question
        self.answer = answer
        self.reward = reward
        self.required_item = required_item
        self.solved = False

    def to_dict(self):
        return {
            "ptype": self.ptype,
            "question": self.question,
            "answer": self.answer,
            "reward": self.reward,
            "required_item": self.required_item,
            "solved": self.solved,
        }

    @classmethod
    def from_dict(cls, d):
        p = cls(d["ptype"], d["question"], d["answer"], d.get("reward"), d.get("required_item"))
        p.solved = d.get("solved", False)
        return p


class Player:
    def __init__(self):
        self.current_room = 0
        self.inventory = []
        self.steps = 0
        self.hints_used = 0
        self.max_hints = 5
        self.notes = []
        self.undo_stack = []
        self.hidden_rooms_found = 0
        self.puzzles_solved = 0

    def to_dict(self):
        return {
            "current_room": self.current_room,
            "inventory": self.inventory,
            "steps": self.steps,
            "hints_used": self.hints_used,
            "max_hints": self.max_hints,
            "notes": self.notes,
            "undo_stack": self.undo_stack,
            "hidden_rooms_found": self.hidden_rooms_found,
            "puzzles_solved": self.puzzles_solved,
        }

    @classmethod
    def from_dict(cls, d):
        p = cls()
        p.current_room = d.get("current_room", 0)
        p.inventory = d.get("inventory", [])
        p.steps = d.get("steps", 0)
        p.hints_used = d.get("hints_used", 0)
        p.max_hints = d.get("max_hints", 5)
        p.notes = d.get("notes", [])
        p.undo_stack = d.get("undo_stack", [])
        p.hidden_rooms_found = d.get("hidden_rooms_found", 0)
        p.puzzles_solved = d.get("puzzles_solved", 0)
        return p


class Game:
    def __init__(self):
        self.rooms = {}
        self.player = None
        self.start_time = None
        self.elapsed = 0
        self.game_active = False
        self.game_won = False
        self.difficulty = "normal"
        self.exit_room = None
        self.player_name = ""
        self.custom_level = None

    def generate_map(self, difficulty="normal"):
        self.difficulty = difficulty
        size_map = {"easy": (3, 4), "normal": (4, 5), "hard": (5, 7)}
        rows, cols = size_map.get(difficulty, (4, 5))

        templates = list(ROOM_TEMPLATES)
        random.shuffle(templates)

        room_count = rows * cols
        used_names = set()
        room_id = 0

        grid = {}
        for r in range(rows):
            for c in range(cols):
                tmpl = templates[room_id % len(templates)]
                name = tmpl["name"]
                desc = tmpl["desc"]
                room = Room(room_id, name, desc)
                self.rooms[room_id] = room
                grid[(r, c)] = room_id
                room_id += 1

        for r in range(rows):
            for c in range(cols):
                rid = grid[(r, c)]
                if r > 0:
                    self.rooms[rid].exits["north"] = grid[(r - 1, c)]
                if r < rows - 1:
                    self.rooms[rid].exits["south"] = grid[(r + 1, c)]
                if c > 0:
                    self.rooms[rid].exits["west"] = grid[(r, c - 1)]
                if c < cols - 1:
                    self.rooms[rid].exits["east"] = grid[(r, c + 1)]

        self._remove_random_walls(grid, rows, cols, difficulty)

        self._place_items(room_count, difficulty)

        self._place_puzzles(room_count, difficulty)

        self._create_hidden_rooms(grid, rows, cols, difficulty)

        start_id = 0
        self.rooms[start_id].name = "起点 · " + self.rooms[start_id].name
        self.rooms[start_id].desc = "你的冒险从这里开始。" + self.rooms[start_id].desc

        exit_candidates = [grid[(rows - 1, c)] for c in range(cols)]
        self.exit_room = max(exit_candidates)
        self.rooms[self.exit_room].name = "终点 · " + self.rooms[self.exit_room].name
        exit_puzzle = Puzzle(
            "riddle",
            "要离开迷宫，请回答：什么门永远关不上？",
            "球门",
            reward="exit_key",
        )
        self.rooms[self.exit_room].puzzles.append(exit_puzzle)

        self.player = Player()
        self.player.current_room = start_id
        self.start_time = time.time()
        self.elapsed = 0
        self.game_active = True
        self.game_won = False

    def _remove_random_walls(self, grid, rows, cols, difficulty):
        remove_count = {"easy": 4, "normal": 2, "hard": 0}.get(difficulty, 2)
        directions = [(0, 1, "east", "west"), (1, 0, "south", "north")]
        for _ in range(remove_count):
            r = random.randint(0, rows - 2)
            c = random.randint(0, cols - 2)
            dr, dc, d1, d2 = random.choice(directions)
            rid1 = grid[(r, c)]
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                rid2 = grid[(nr, nc)]
                if d1 not in self.rooms[rid1].exits:
                    self.rooms[rid1].exits[d1] = rid2
                    self.rooms[rid2].exits[d2] = rid1

    def _place_items(self, room_count, difficulty):
        item_count = {"easy": 8, "normal": 6, "hard": 4}.get(difficulty, 6)
        available_items = list(ITEM_TEMPLATES)
        random.shuffle(available_items)

        for recipe in COMBINATION_RECIPES:
            for item_name in recipe["items"]:
                found = next((i for i in available_items if i["name"] == item_name), None)
                if found:
                    item_copy = dict(found)
                    target_room = random.randint(1, room_count - 2) if room_count > 2 else 0
                    self.rooms[target_room].items.append(item_copy)

        placed = set()
        for i in range(min(item_count, len(available_items))):
            item = available_items[i]
            if item["name"] in placed:
                continue
            item_copy = dict(item)
            target_room = random.randint(1, room_count - 1)
            self.rooms[target_room].items.append(item_copy)
            placed.add(item["name"])

    def _place_puzzles(self, room_count, difficulty):
        puzzle_count = {"easy": 3, "normal": 5, "hard": 7}.get(difficulty, 5)
        riddles = list(RIDDLES)
        random.shuffle(riddles)

        candidates = list(range(1, room_count))
        random.shuffle(candidates)
        for i in range(min(puzzle_count, len(riddles), len(candidates))):
            rid = candidates[i]
            riddle = riddles[i]
            ptype = random.choice(["riddle", "mechanism"])
            puzzle = Puzzle(
                ptype=ptype,
                question=riddle["q"] if ptype == "riddle" else f"机关：转动把手到正确的位置。{riddle['q']}",
                answer=riddle["a"],
                reward={"name": f"谜题碎片·{i + 1}", "desc": f"第{i + 1}块谜题碎片，收集所有碎片才能开启终点之门。", "type": "fragment"},
            )
            self.rooms[rid].puzzles.append(puzzle)

    def _create_hidden_rooms(self, grid, rows, cols, difficulty):
        hidden_count = {"easy": 1, "normal": 2, "hard": 3}.get(difficulty, 2)
        templates = list(ROOM_TEMPLATES)
        random.shuffle(templates)

        next_id = rows * cols
        directions = ["north", "south", "east", "west"]

        for i in range(hidden_count):
            tmpl = templates[i % len(templates)]
            room = Room(next_id, "隐藏 · " + tmpl["name"], "【隐藏房间】" + tmpl["desc"])
            room.is_hidden = True
            room.reveal_condition = {"type": "item", "item": "强效显影剂"}

            source_r = random.randint(0, rows - 1)
            source_c = random.randint(0, cols - 1)
            source_id = grid[(source_r, source_c)]
            d = random.choice(directions)

            room.exits[OPPOSITE[d]] = source_id
            self.rooms[source_id].hidden_exits[d] = next_id

            bonus_item = {"name": f"远古遗物·{i + 1}", "desc": f"一件来自远古的神秘遗物，散发着淡淡的光芒。", "type": "artifact"}
            room.items.append(bonus_item)

            self.rooms[next_id] = room
            next_id += 1

    def load_custom_level(self, filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.rooms = {}
            for rd in data.get("rooms", []):
                room = Room.from_dict(rd)
                self.rooms[room.id] = room

            self.player = Player()
            self.player.current_room = data.get("start_room", 0)
            self.exit_room = data.get("exit_room", max(self.rooms.keys()) if self.rooms else 0)
            self.difficulty = data.get("difficulty", "normal")
            self.start_time = time.time()
            self.elapsed = 0
            self.game_active = True
            self.game_won = False
            self.custom_level = filepath
            return True, f"自定义关卡加载成功！共 {len(self.rooms)} 个房间。"
        except FileNotFoundError:
            return False, f"文件不存在：{filepath}"
        except json.JSONDecodeError:
            return False, f"文件格式错误：{filepath}"
        except Exception as e:
            return False, f"加载失败：{str(e)}"

    def save_game(self, filename):
        if not self.game_active:
            return False, "没有进行中的游戏可以保存。"
        os.makedirs(SAVE_DIR, exist_ok=True)
        filepath = os.path.join(SAVE_DIR, filename if filename.endswith(".json") else filename + ".json")
        data = {
            "rooms": {str(k): v.to_dict() for k, v in self.rooms.items()},
            "player": self.player.to_dict(),
            "elapsed": self.elapsed + (time.time() - self.start_time if self.start_time else 0),
            "difficulty": self.difficulty,
            "exit_room": self.exit_room,
            "custom_level": self.custom_level,
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True, f"游戏已保存到 {filepath}"

    def load_game(self, filename):
        filepath = os.path.join(SAVE_DIR, filename if filename.endswith(".json") else filename + ".json")
        if not os.path.exists(filepath):
            return False, f"存档不存在：{filepath}"
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.rooms = {}
            for k, v in data["rooms"].items():
                room = Room.from_dict(v)
                self.rooms[int(k)] = room

            self.player = Player.from_dict(data["player"])
            self.elapsed = data.get("elapsed", 0)
            self.difficulty = data.get("difficulty", "normal")
            self.exit_room = data.get("exit_room", None)
            self.custom_level = data.get("custom_level", None)
            self.start_time = time.time()
            self.game_active = True
            self.game_won = False
            return True, f"存档加载成功！你回到了【{self.rooms[self.player.current_room].name}】"
        except Exception as e:
            return False, f"加载失败：{str(e)}"

    def look(self):
        if not self.game_active:
            return "没有进行中的游戏。"
        room = self.rooms[self.player.current_room]
        lines = []
        lines.append(f"\n{'═' * 50}")
        lines.append(f"  📍 {room.name}")
        lines.append(f"{'═' * 50}")
        lines.append(f"  {room.desc}")
        lines.append("")

        if room.exits:
            exit_strs = []
            for d, rid in room.exits.items():
                r = self.rooms[rid]
                mark = "  " if not r.is_hidden else "? "
                exit_strs.append(f"{mark}{d.upper()} → {r.name}")
            lines.append("  出口：" + " | ".join(exit_strs))

        if room.hidden_exits:
            lines.append("  你感觉这里还有隐藏的通道……")

        if room.items:
            lines.append("  物品：" + ", ".join(f"[{it['name']}]" for it in room.items))

        if room.puzzles:
            for i, p in enumerate(room.puzzles):
                status = "✅ 已解决" if p.solved else "❓ 待解"
                lines.append(f"  谜题{i + 1}（{p.ptype}）：{status}")

        lines.append(f"{'═' * 50}")
        return "\n".join(lines)

    def move(self, direction):
        if not self.game_active:
            return "没有进行中的游戏。"
        d = DIRECTIONS.get(direction.lower())
        if not d:
            return f"无效方向：{direction}。可用方向：N/S/E/W 或 north/south/east/west"

        room = self.rooms[self.player.current_room]

        if d in room.exits:
            target_id = room.exits[d]
        elif d in room.hidden_exits:
            target_id = room.hidden_exits[d]
        else:
            return f"这个方向没有出路。可走方向：{', '.join(room.exits.keys())}"

        target_room = self.rooms[target_id]
        if target_room.is_hidden and target_room.reveal_condition:
            cond = target_room.reveal_condition
            if cond["type"] == "item":
                if not any(it["name"] == cond["item"] for it in self.player.inventory):
                    return "那个方向似乎有一堵无形的墙壁，你无法通过。也许需要某种特殊物品……"

        self.player.undo_stack.append({
            "action": "move",
            "from": self.player.current_room,
            "to": target_id,
        })

        self.player.current_room = target_id
        self.player.steps += 1

        if not target_room.visited:
            target_room.visited = True
            if target_room.is_hidden:
                self.player.hidden_rooms_found += 1
                return f"🎉 你发现了一个隐藏房间！\n{self.look()}"
            return f"你来到了一个新的地方！\n{self.look()}"
        return self.look()

    def pickup(self, item_name):
        if not self.game_active:
            return "没有进行中的游戏。"
        room = self.rooms[self.player.current_room]
        for i, item in enumerate(room.items):
            if item["name"] == item_name or item_name.lower() in item["name"].lower():
                picked = room.items.pop(i)
                self.player.inventory.append(picked)
                self.player.undo_stack.append({"action": "pickup", "item": picked, "room": self.player.current_room})
                self._check_reveal_hidden(picked)
                return f"拾取了【{picked['name']}】\n  {picked['desc']}"
        return f"这里没有叫「{item_name}」的物品。可用物品：" + ", ".join(f"[{it['name']}]" for it in room.items) if room.items else "这个房间里没有可拾取的物品。"

    def _check_reveal_hidden(self, picked_item):
        for rid, room in self.rooms.items():
            if room.is_hidden and room.reveal_condition:
                cond = room.reveal_condition
                if cond["type"] == "item" and cond["item"] == picked_item["name"]:
                    for src_rid, src_room in self.rooms.items():
                        for d, hidden_rid in list(src_room.hidden_exits.items()):
                            if hidden_rid == rid:
                                src_room.exits[d] = rid
                                del src_room.hidden_exits[d]
                                room.reveal_condition = None
                                break

    def use(self, item_name):
        if not self.game_active:
            return "没有进行中的游戏。"
        inv_item = None
        for it in self.player.inventory:
            if it["name"] == item_name or item_name.lower() in it["name"].lower():
                inv_item = it
                break
        if not inv_item:
            return f"你的背包里没有「{item_name}」。"

        room = self.rooms[self.player.current_room]
        for puzzle in room.puzzles:
            if not puzzle.solved and puzzle.required_item:
                if puzzle.required_item == inv_item["name"] or inv_item["type"] == puzzle.required_item:
                    puzzle.solved = True
                    self.player.puzzles_solved += 1
                    result = f"你使用了【{inv_item['name']}】！机关被触发了！"
                    if puzzle.reward:
                        if isinstance(puzzle.reward, dict):
                            self.player.inventory.append(puzzle.reward)
                            result += f"\n获得奖励：【{puzzle.reward['name']}】\n  {puzzle.reward['desc']}"
                        elif puzzle.reward == "exit_key":
                            result += "\n终点之门已为你打开！使用 move 命令走向出口吧！"
                    self.player.inventory.remove(inv_item)
                    self.player.undo_stack.append({"action": "use", "item": inv_item, "puzzle_solved": True})
                    return result

        if inv_item["type"] == "potion" and "显影" in inv_item["name"]:
            revealed = []
            for rid, room in self.rooms.items():
                if room.is_hidden and room.reveal_condition and room.reveal_condition["type"] == "item":
                    if room.reveal_condition["item"] == inv_item["name"]:
                        for src_rid, src_room in self.rooms.items():
                            for d, hidden_rid in list(src_room.hidden_exits.items()):
                                if hidden_rid == rid:
                                    src_room.exits[d] = rid
                                    del src_room.hidden_exits[d]
                                    room.reveal_condition = None
                                    revealed.append(room.name)
                                    break
            self.player.inventory.remove(inv_item)
            self.player.undo_stack.append({"action": "use", "item": inv_item, "revealed": revealed})
            if revealed:
                return f"你使用了【{inv_item['name']}】！隐藏通道显现了：{', '.join(revealed)}"
            return f"你使用了【{inv_item['name']}】，但这里没有需要显影的隐藏通道。"

        if inv_item["type"] == "tool":
            return f"你端详着【{inv_item['name']}】。{inv_item['desc']} 也许在特定的地方能派上用场。"

        return f"在这里使用【{inv_item['name']}】似乎没有效果。试试别的地方？"

    def combine(self, item1_name, item2_name):
        if not self.game_active:
            return "没有进行中的游戏。"
        inv_names = [it["name"] for it in self.player.inventory]
        item1 = None
        item2 = None
        for it in self.player.inventory:
            if it["name"] == item1_name or item1_name.lower() in it["name"].lower():
                item1 = it
            if it["name"] == item2_name or item2_name.lower() in it["name"].lower():
                item2 = it
        if not item1:
            return f"背包中没有「{item1_name}」。"
        if not item2:
            return f"背包中没有「{item2_name}」。"

        for recipe in COMBINATION_RECIPES:
            recipe_set = set(recipe["items"])
            have_set = {item1["name"], item2["name"]}
            if recipe_set == have_set:
                self.player.inventory.remove(item1)
                self.player.inventory.remove(item2)
                result_item = {"name": recipe["result"], "desc": recipe["result_desc"], "type": recipe["result_type"]}
                self.player.inventory.append(result_item)
                self.player.undo_stack.append({"action": "combine", "item1": item1, "item2": item2, "result": result_item})
                return f"✨ 组合成功！【{item1['name']}】+【{item2['name']}】=【{result_item['name']}】\n  {result_item['desc']}"

        return f"【{item1['name']}】和【{item2['name']}】无法组合。"

    def solve_puzzle(self, answer):
        if not self.game_active:
            return "没有进行中的游戏。"
        room = self.rooms[self.player.current_room]
        for puzzle in room.puzzles:
            if not puzzle.solved:
                if answer.strip() == puzzle.answer:
                    puzzle.solved = True
                    self.player.puzzles_solved += 1
                    result = "🎉 回答正确！"
                    if puzzle.reward:
                        if isinstance(puzzle.reward, dict):
                            self.player.inventory.append(puzzle.reward)
                            result += f"\n获得奖励：【{puzzle.reward['name']}】\n  {puzzle.reward['desc']}"
                        elif puzzle.reward == "exit_key":
                            self.game_won = True
                            self.game_active = False
                            score = self.calculate_score()
                            result += f"\n\n{'═' * 50}"
                            result += f"\n  🏆 恭喜你逃出了语义迷宫！"
                            result += f"\n  最终评分：{score} 分"
                            result += f"\n  步数：{self.player.steps}"
                            result += f"\n  用时：{self.format_time(self.elapsed + time.time() - self.start_time)}"
                            result += f"\n  谜题解决：{self.player.puzzles_solved}"
                            result += f"\n  隐藏房间：{self.player.hidden_rooms_found}"
                            result += f"\n  使用提示：{self.player.hints_used}"
                            result += f"\n{'═' * 50}"
                    self.player.undo_stack.append({"action": "solve", "puzzle_solved": True})
                    return result
                else:
                    return f"「{answer}」不是正确答案。再想想？"
        return "这个房间里没有未解的谜题。"

    def get_hint(self):
        if not self.game_active:
            return "没有进行中的游戏。"
        if self.player.hints_used >= self.player.max_hints:
            return f"你已经用完了所有提示（{self.player.max_hints}次）。"

        room = self.rooms[self.player.current_room]
        hints = []

        for puzzle in room.puzzles:
            if not puzzle.solved:
                if puzzle.ptype == "riddle":
                    answer_len = len(puzzle.answer)
                    hints.append(f"谜语答案是{answer_len}个字")
                    if answer_len > 1:
                        hints.append(f"答案的第一个字是「{puzzle.answer[0]}」")
                elif puzzle.ptype == "mechanism":
                    hints.append("也许你需要找到特定的道具来触发这个机关")

        for d, rid in room.hidden_exits.items():
            target = self.rooms[rid]
            if target.is_hidden and target.reveal_condition:
                cond = target.reveal_condition
                if cond["type"] == "item":
                    hints.append(f"你需要「{cond['item']}」来发现隐藏通道")

        if room.items:
            hints.append(f"这个房间有可以拾取的物品：{', '.join(it['name'] for it in room.items)}")

        if not hints:
            hints.append(random.choice(HINTS_POOL))

        self.player.hints_used += 1
        self.player.undo_stack.append({"action": "hint"})
        remaining = self.player.max_hints - self.player.hints_used
        return f"💡 提示：{random.choice(hints)}\n  （剩余提示次数：{remaining}）"

    def show_map(self):
        if not self.game_active:
            return "没有进行中的游戏。"
        lines = []
        lines.append(f"\n{'═' * 50}")
        lines.append("  🗺️  迷宫地图（已探索区域）")
        lines.append(f"{'═' * 50}")

        visited_rooms = {rid: room for rid, room in self.rooms.items() if room.visited}
        current = self.player.current_room

        if not visited_rooms:
            lines.append("  你还没有探索任何区域。")
        else:
            for rid, room in sorted(visited_rooms.items()):
                marker = " ◀ 你在这里" if rid == current else ""
                hidden_mark = " 🔒" if room.is_hidden else ""
                lines.append(f"  [{rid:02d}] {room.name}{hidden_mark}{marker}")
                exit_parts = []
                for d, target_id in room.exits.items():
                    if target_id in self.rooms:
                        target_name = self.rooms[target_id].name if self.rooms[target_id].visited else "???"
                        exit_parts.append(f"{d.upper()}→[{target_id:02d}]{target_name}")
                for d, target_id in room.hidden_exits.items():
                    exit_parts.append(f"{d.upper()}→[??]隐藏通道")
                if exit_parts:
                    lines.append(f"       {' | '.join(exit_parts)}")
                if room.items:
                    lines.append(f"       物品：{', '.join(it['name'] for it in room.items)}")
                unsolved = [p for p in room.puzzles if not p.solved]
                if unsolved:
                    lines.append(f"       未解谜题：{len(unsolved)}个")

        lines.append(f"{'═' * 50}")
        return "\n".join(lines)

    def show_inventory(self):
        if not self.game_active:
            return "没有进行中的游戏。"
        lines = []
        lines.append(f"\n{'═' * 50}")
        lines.append("  🎒 背包")
        lines.append(f"{'═' * 50}")
        if not self.player.inventory:
            lines.append("  背包是空的。")
        else:
            for i, item in enumerate(self.player.inventory, 1):
                lines.append(f"  {i}. 【{item['name']}】({item['type']})")
                lines.append(f"     {item['desc']}")
        lines.append(f"{'═' * 50}")
        return "\n".join(lines)

    def add_note(self, text):
        if not self.game_active:
            return "没有进行中的游戏。"
        self.player.notes.append(text)
        return f"📝 笔记已添加：{text}"

    def show_notes(self):
        if not self.game_active:
            return "没有进行中的游戏。"
        lines = []
        lines.append(f"\n{'═' * 50}")
        lines.append("  📝 线索笔记")
        lines.append(f"{'═' * 50}")
        if not self.player.notes:
            lines.append("  还没有记录任何笔记。")
        else:
            for i, note in enumerate(self.player.notes, 1):
                lines.append(f"  {i}. {note}")
        lines.append(f"{'═' * 50}")
        return "\n".join(lines)

    def clear_notes(self):
        if not self.game_active:
            return "没有进行中的游戏。"
        self.player.notes.clear()
        return "笔记已清空。"

    def undo(self):
        if not self.game_active:
            return "没有进行中的游戏。"
        if not self.player.undo_stack:
            return "没有可以撤销的操作。"
        action = self.player.undo_stack.pop()
        atype = action["action"]

        if atype == "move":
            self.player.current_room = action["from"]
            self.player.steps = max(0, self.player.steps - 1)
            return f"已撤销移动，回到了【{self.rooms[action['from']].name}】"
        elif atype == "pickup":
            item = action["item"]
            room = self.rooms.get(action["room"], self.rooms[self.player.current_room])
            room.items.append(item)
            if item in self.player.inventory:
                self.player.inventory.remove(item)
            return f"已撤销拾取【{item['name']}】"
        elif atype == "combine":
            result = action["result"]
            if result in self.player.inventory:
                self.player.inventory.remove(result)
            self.player.inventory.append(action["item1"])
            self.player.inventory.append(action["item2"])
            return f"已撤销组合，物品已还原"
        elif atype == "use":
            return "使用物品的操作无法撤销。"
        elif atype == "solve":
            return "解谜操作无法撤销。"
        elif atype == "hint":
            self.player.hints_used = max(0, self.player.hints_used - 1)
            return "已撤销提示使用。"
        return "无法撤销此操作。"

    def calculate_score(self):
        total_time = self.elapsed + (time.time() - self.start_time if self.start_time else 0)
        base = 1000
        base += self.player.puzzles_solved * 100
        base += self.player.hidden_rooms_found * 200
        base -= self.player.steps * 2
        base -= self.player.hints_used * 50
        base -= int(total_time / 10)
        visited_count = sum(1 for r in self.rooms.values() if r.visited)
        base += visited_count * 30
        return max(0, base)

    def format_time(self, seconds):
        m = int(seconds) // 60
        s = int(seconds) % 60
        return f"{m}分{s}秒"

    def get_status(self):
        if not self.game_active:
            return ""
        total_time = self.elapsed + (time.time() - self.start_time if self.start_time else 0)
        visited = sum(1 for r in self.rooms.values() if r.visited)
        total = len(self.rooms)
        return f"  ⏱ {self.format_time(total_time)} | 👣 {self.player.steps}步 | 🗺 {visited}/{total}房间 | 💡 剩余提示{self.player.max_hints - self.player.hints_used}次"

    def save_rank(self, name):
        total_time = self.elapsed + (time.time() - self.start_time if self.start_time else 0)
        score = self.calculate_score()
        entry = {
            "name": name or "匿名冒险者",
            "score": score,
            "steps": self.player.steps,
            "time": round(total_time, 1),
            "difficulty": self.difficulty,
            "puzzles_solved": self.player.puzzles_solved,
            "hidden_rooms": self.player.hidden_rooms_found,
            "date": time.strftime("%Y-%m-%d %H:%M"),
        }
        ranks = []
        if os.path.exists(RANK_FILE):
            try:
                with open(RANK_FILE, "r", encoding="utf-8") as f:
                    ranks = json.load(f)
            except Exception:
                ranks = []
        ranks.append(entry)
        ranks.sort(key=lambda x: x["score"], reverse=True)
        ranks = ranks[:20]
        with open(RANK_FILE, "w", encoding="utf-8") as f:
            json.dump(ranks, f, ensure_ascii=False, indent=2)
        return score

    def show_rank(self):
        if not os.path.exists(RANK_FILE):
            return "还没有排行榜记录。完成一局游戏后即可上榜！"
        try:
            with open(RANK_FILE, "r", encoding="utf-8") as f:
                ranks = json.load(f)
        except Exception:
            return "排行榜数据损坏。"

        lines = []
        lines.append(f"\n{'═' * 60}")
        lines.append("  🏆 排行榜 TOP 20")
        lines.append(f"{'═' * 60}")
        lines.append(f"  {'#':<4}{'名字':<12}{'分数':<8}{'步数':<6}{'用时':<10}{'难度':<6}")
        lines.append(f"  {'─' * 52}")
        for i, r in enumerate(ranks[:20], 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i:<4}"
            lines.append(f"  {medal}{r['name']:<10}{r['score']:<8}{r['steps']:<6}{r.get('time', 0):<10.1f}{r.get('difficulty', 'N/A'):<6}")
        lines.append(f"{'═' * 60}")
        return "\n".join(lines)


def print_banner():
    banner = r"""
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║     🏰 语 义 迷 宫 🏰                                 ║
    ║     Semantic Labyrinth - Puzzle Adventure             ║
    ║                                                       ║
    ║     在文字构筑的迷宫中，解开谜语，                      ║
    ║     发现隐藏通道，找到通往出口的路。                    ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """
    print(banner)


def print_help():
    help_text = """
  ═══════════════════════════════════════════════════════
   📖 命令列表
  ═══════════════════════════════════════════════════════

   start [easy|normal|hard]   开始新游戏（默认 normal）
   load <存档名>              读取存档
   custom <文件路径>          加载自定义关卡
   look                       查看当前房间
   map                        显示已探索的地图
   move <方向>                移动（N/S/E/W 或 north/south/east/west）
   pickup <物品名>            拾取物品
   use <物品名>               使用物品
   combine <物品1> <物品2>    组合物品
   answer <答案>              回答谜语
   backpack                   查看背包
   hint                       获取提示（有限次数）
   note add <内容>            添加笔记
   note show                  查看笔记
   note clear                 清空笔记
   undo                       撤销上一步操作
   save <存档名>              保存游戏
   rank                       查看排行榜
   status                     查看当前状态
   help                       显示帮助
   quit                       退出游戏

  ═══════════════════════════════════════════════════════
"""
    print(help_text)


def main():
    print_banner()
    game = Game()
    print("  欢迎来到语义迷宫！输入 help 查看命令列表，输入 start 开始冒险。\n")

    while True:
        try:
            if game.game_active:
                status = game.get_status()
                room = game.rooms.get(game.player.current_room)
                prompt = f"\n  [{room.name if room else '?'}] > " if room else "\n  > "
                if status:
                    print(status)
            else:
                prompt = "\n  语义迷宫 > "

            raw = input(prompt).strip()
            if not raw:
                continue

            parts = raw.split()
            cmd = parts[0].lower()
            args = parts[1:]

            if cmd in ("quit", "exit", "q"):
                if game.game_active:
                    print("  你还有未完成的冒险！确定要退出吗？(y/n)")
                    confirm = input("  > ").strip().lower()
                    if confirm == "y":
                        print("  再见，冒险者！期待你的归来。")
                        break
                else:
                    print("  再见，冒险者！期待你的归来。")
                    break

            elif cmd == "help" or cmd == "h" or cmd == "?":
                print_help()

            elif cmd == "start":
                if game.game_active:
                    print("  已有进行中的游戏。确定要重新开始吗？(y/n)")
                    confirm = input("  > ").strip().lower()
                    if confirm != "y":
                        continue
                difficulty = args[0] if args and args[0] in ("easy", "normal", "hard") else "normal"
                game = Game()
                game.generate_map(difficulty)
                game.rooms[game.player.current_room].visited = True
                print(f"\n  🎮 新游戏开始！难度：{difficulty}")
                print(f"  迷宫中有 {len(game.rooms)} 个房间等待探索。")
                print("  找到出路，解开所有谜题吧！")
                print(game.look())

            elif cmd == "load":
                if not args:
                    print("  用法：load <存档名>")
                    if os.path.exists(SAVE_DIR):
                        saves = [f for f in os.listdir(SAVE_DIR) if f.endswith(".json")]
                        if saves:
                            print(f"  可用存档：{', '.join(saves)}")
                    continue
                success, msg = game.load_game(args[0])
                print(f"  {msg}")

            elif cmd == "custom":
                if not args:
                    print("  用法：custom <关卡文件路径.json>")
                    continue
                game = Game()
                success, msg = game.load_custom_level(args[0])
                print(f"  {msg}")
                if success:
                    game.rooms[game.player.current_room].visited = True
                    print(game.look())

            elif cmd == "save":
                if not args:
                    print("  用法：save <存档名>")
                    continue
                success, msg = game.save_game(args[0])
                print(f"  {msg}")

            elif cmd == "look" or cmd == "l":
                print(game.look())

            elif cmd == "map" or cmd == "m":
                print(game.show_map())

            elif cmd in ("move", "go"):
                if not args:
                    print("  用法：move <方向> (N/S/E/W 或 north/south/east/west)")
                    continue
                print(game.move(args[0]))

            elif cmd in ("n", "s", "e", "w", "north", "south", "east", "west"):
                print(game.move(cmd))

            elif cmd in ("pickup", "pick", "get", "take"):
                if not args:
                    print("  用法：pickup <物品名>")
                    room = game.rooms.get(game.player.current_room)
                    if room and room.items:
                        print(f"  可拾取：{', '.join(it['name'] for it in room.items)}")
                    continue
                print(game.pickup(" ".join(args)))

            elif cmd in ("backpack", "bag", "inventory", "inv", "i"):
                print(game.show_inventory())

            elif cmd == "use":
                if not args:
                    print("  用法：use <物品名>")
                    if game.player and game.player.inventory:
                        print(f"  背包物品：{', '.join(it['name'] for it in game.player.inventory)}")
                    continue
                print(game.use(" ".join(args)))

            elif cmd == "combine":
                if len(args) < 2:
                    print("  用法：combine <物品1> <物品2>")
                    continue
                mid = len(args) // 2
                item1 = " ".join(args[:mid])
                item2 = " ".join(args[mid:])
                print(game.combine(item1, item2))

            elif cmd in ("answer", "ans"):
                if not args:
                    print("  用法：answer <答案>")
                    continue
                print(game.solve_puzzle(" ".join(args)))

            elif cmd == "hint":
                print(game.get_hint())

            elif cmd == "note":
                if not args or args[0] == "show":
                    print(game.show_notes())
                elif args[0] == "add":
                    if len(args) < 2:
                        print("  用法：note add <内容>")
                    else:
                        print(game.add_note(" ".join(args[1:])))
                elif args[0] == "clear":
                    print(game.clear_notes())
                else:
                    print("  用法：note [add|show|clear]")

            elif cmd == "undo":
                print(game.undo())

            elif cmd == "rank":
                print(game.show_rank())

            elif cmd == "status":
                if game.game_active:
                    total_time = game.elapsed + (time.time() - game.start_time if game.start_time else 0)
                    visited = sum(1 for r in game.rooms.values() if r.visited)
                    total = len(game.rooms)
                    print(f"\n  ═══════════════════════════════════════")
                    print(f"  📊 状态")
                    print(f"  ═══════════════════════════════════════")
                    print(f"  当前位置：{game.rooms[game.player.current_room].name}")
                    print(f"  已探索：{visited}/{total} 房间")
                    print(f"  步数：{game.player.steps}")
                    print(f"  用时：{game.format_time(total_time)}")
                    print(f"  谜题解决：{game.player.puzzles_solved}")
                    print(f"  隐藏房间：{game.player.hidden_rooms_found}")
                    print(f"  使用提示：{game.player.hints_used}/{game.player.max_hints}")
                    print(f"  背包物品：{len(game.player.inventory)}")
                    print(f"  难度：{game.difficulty}")
                    print(f"  ═══════════════════════════════════════")
                else:
                    print("  没有进行中的游戏。")

            else:
                print(f"  未知命令：{cmd}。输入 help 查看命令列表。")

        except KeyboardInterrupt:
            print("\n\n  输入 quit 退出游戏。")
        except EOFError:
            print("\n  再见！")
            break
        except Exception as e:
            print(f"  发生错误：{e}")


if __name__ == "__main__":
    main()
