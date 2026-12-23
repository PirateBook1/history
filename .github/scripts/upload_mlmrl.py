#!/usr/bin/env python3
import os, sys, json, time, hashlib, shutil, urllib.request, urllib.parse, traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

TOKEN = os.environ.get('HF_TOKEN')
if not TOKEN:
    raise SystemExit('HF_TOKEN missing')
REPO = 'VoiceOfML/MLMRL-Library'
FORK_COMMIT = '73f44e657a998fc1f4f9707cabc7339654af427b'
DL_DIR = '/tmp/mlmrl_dl'
os.makedirs(DL_DIR, exist_ok=True)
os.environ['HF_HUB_DISABLE_XET'] = '1'
os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'

PLAN = {
 "fork_commit": "73f44e657a998fc1f4f9707cabc7339654af427b",
 "items": [
  {
   "fn": "亲历重庆大武斗——重庆反到底派一号勤务员自述（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川/亲历重庆大武斗——重庆反到底派一号勤务员自述（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川",
   "size": 75623273,
   "batch": "四川回忆录"
  },
  {
   "fn": "亲历重庆大武斗——重庆反到底派一号勤务员自述（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川/亲历重庆大武斗——重庆反到底派一号勤务员自述（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川",
   "size": 74352491,
   "batch": "四川回忆录"
  },
  {
   "fn": "周恩来传（三）（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/人物与回忆/周恩来传（三）（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/人物与回忆",
   "size": 5665223,
   "batch": "人物与回忆-周恩来传"
  },
  {
   "fn": "周恩来传（三）（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/人物与回忆/周恩来传（三）（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/人物与回忆",
   "size": 44738736,
   "batch": "人物与回忆-周恩来传"
  },
  {
   "fn": "周恩来传（三）（3）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/人物与回忆/周恩来传（三）（3）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/人物与回忆",
   "size": 84772582,
   "batch": "人物与回忆-周恩来传"
  },
  {
   "fn": "周恩来传（四）（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/人物与回忆/周恩来传（四）（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/人物与回忆",
   "size": 59224010,
   "batch": "人物与回忆-周恩来传"
  },
  {
   "fn": "周恩来传（四）（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/人物与回忆/周恩来传（四）（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/人物与回忆",
   "size": 57893885,
   "batch": "人物与回忆-周恩来传"
  },
  {
   "fn": "周恩来年谱  1949-1976  下.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/人物与回忆/周恩来年谱  1949-1976  下.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/人物与回忆",
   "size": 57056849,
   "batch": "人物与回忆-周恩来年谱"
  },
  {
   "fn": "外交部文革纪实.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央/外交部文革纪实.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央",
   "size": 87466922,
   "batch": "中央-外交部"
  },
  {
   "fn": "天河风云.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-河南/天河风云.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-河南",
   "size": 61194762,
   "batch": "河南-天河风云"
  },
  {
   "fn": "天津文革亲历纪事（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-天津/天津文革亲历纪事（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-天津",
   "size": 72760659,
   "batch": "天津回忆录"
  },
  {
   "fn": "天津文革亲历纪事（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-天津/天津文革亲历纪事（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-天津",
   "size": 68928319,
   "batch": "天津回忆录"
  },
  {
   "fn": "奉献——我经历的无产阶级文化大革命.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北/奉献——我经历的无产阶级文化大革命.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北",
   "size": 3029353,
   "batch": "湖北回忆录"
  },
  {
   "fn": "峥嵘岁月——回忆武汉百万雄师.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北/峥嵘岁月——回忆武汉百万雄师.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北",
   "size": 2658721,
   "batch": "湖北回忆录"
  },
  {
   "fn": "师劫——北京师范大学文革亲历者文集（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-北京/师劫——北京师范大学文革亲历者文集（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-北京",
   "size": 56855115,
   "batch": "北京-师劫"
  },
  {
   "fn": "师劫——北京师范大学文革亲历者文集（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-北京/师劫——北京师范大学文革亲历者文集（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-北京",
   "size": 62314639,
   "batch": "北京-师劫"
  },
  {
   "fn": "师劫——北京师范大学文革亲历者文集（3）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-北京/师劫——北京师范大学文革亲历者文集（3）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-北京",
   "size": 56526544,
   "batch": "北京-师劫"
  },
  {
   "fn": "师劫——北京师范大学文革亲历者文集（4）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-北京/师劫——北京师范大学文革亲历者文集（4）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-北京",
   "size": 57728489,
   "batch": "北京-师劫"
  },
  {
   "fn": "我亲历的国防科委文革（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央/我亲历的国防科委文革（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央",
   "size": 51794392,
   "batch": "中央-国防科委"
  },
  {
   "fn": "我亲历的国防科委文革（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央/我亲历的国防科委文革（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央",
   "size": 51654727,
   "batch": "中央-国防科委"
  },
  {
   "fn": "我亲历的国防科委文革（3）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央/我亲历的国防科委文革（3）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央",
   "size": 51084255,
   "batch": "中央-国防科委"
  },
  {
   "fn": "我亲历的国防科委文革（4）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央/我亲历的国防科委文革（4）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-中央",
   "size": 52790206,
   "batch": "中央-国防科委"
  },
  {
   "fn": "我和武汉新公校.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北/我和武汉新公校.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北",
   "size": 2807614,
   "batch": "湖北回忆录"
  },
  {
   "fn": "我的造反生涯——重庆涪陵忠实兵总负责人的回忆.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川/我的造反生涯——重庆涪陵忠实兵总负责人的回忆.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川",
   "size": 67075376,
   "batch": "四川回忆录"
  },
  {
   "fn": "文化大革命：史实与研究（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/文化大革命：史实与研究（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 71438717,
   "batch": "研究-史实与研究"
  },
  {
   "fn": "文化大革命：史实与研究（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/文化大革命：史实与研究（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 75149271,
   "batch": "研究-史实与研究"
  },
  {
   "fn": "文革五十年：毛泽东遗产和当代中国（上）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/文革五十年：毛泽东遗产和当代中国（上）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 3614908,
   "batch": "研究-文革五十年"
  },
  {
   "fn": "文革五十年：毛泽东遗产和当代中国（下）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/文革五十年：毛泽东遗产和当代中国（下）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 3433089,
   "batch": "研究-文革五十年"
  },
  {
   "fn": "机关——武汉市委机关文革回忆.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北/机关——武汉市委机关文革回忆.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北",
   "size": 1712406,
   "batch": "湖北回忆录"
  },
  {
   "fn": "林彪事件完整调查（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/人物与回忆/林彪事件完整调查（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/人物与回忆",
   "size": 68375349,
   "batch": "人物与回忆-林彪事件"
  },
  {
   "fn": "林彪事件完整调查（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/人物与回忆/林彪事件完整调查（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/人物与回忆",
   "size": 82740557,
   "batch": "人物与回忆-林彪事件"
  },
  {
   "fn": "烈火·永生——怀念胡厚民.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北/烈火·永生——怀念胡厚民.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北",
   "size": 8610958,
   "batch": "湖北回忆录"
  },
  {
   "fn": "红水院——武汉水利电力学院文革纪实.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北/红水院——武汉水利电力学院文革纪实.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北",
   "size": 12005776,
   "batch": "湖北回忆录"
  },
  {
   "fn": "脱轨的革命——毛泽东时代的中国（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/脱轨的革命——毛泽东时代的中国（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 89596073,
   "batch": "研究-脱轨的革命"
  },
  {
   "fn": "脱轨的革命——毛泽东时代的中国（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/脱轨的革命——毛泽东时代的中国（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 92295283,
   "batch": "研究-脱轨的革命"
  },
  {
   "fn": "蓦然回首.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川/蓦然回首.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川",
   "size": 11207501,
   "batch": "四川回忆录"
  },
  {
   "fn": "贵州风云（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革史与地方史/贵州风云（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革史与地方史",
   "size": 59365687,
   "batch": "地方史-贵州风云"
  },
  {
   "fn": "贵州风云（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革史与地方史/贵州风云（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革史与地方史",
   "size": 65366033,
   "batch": "地方史-贵州风云"
  },
  {
   "fn": "赤子——武汉水利电力学院文革回忆.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北/赤子——武汉水利电力学院文革回忆.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-湖北",
   "size": 4862244,
   "batch": "湖北回忆录"
  },
  {
   "fn": "重庆文革口述史——黄廉访谈录.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川/重庆文革口述史——黄廉访谈录.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文化大革命档案/回忆录-四川",
   "size": 846371,
   "batch": "四川回忆录"
  },
  {
   "fn": "风暴历程—文革中的人民解放军 上册（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/风暴历程—文革中的人民解放军 上册（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 39198389,
   "batch": "研究-风暴历程-上册"
  },
  {
   "fn": "风暴历程—文革中的人民解放军 上册（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/风暴历程—文革中的人民解放军 上册（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 57696933,
   "batch": "研究-风暴历程-上册"
  },
  {
   "fn": "风暴历程—文革中的人民解放军 上册（3）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/风暴历程—文革中的人民解放军 上册（3）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 62683878,
   "batch": "研究-风暴历程-上册"
  },
  {
   "fn": "风暴历程—文革中的人民解放军 下册（1）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/风暴历程—文革中的人民解放军 下册（1）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 49767622,
   "batch": "研究-风暴历程-下册"
  },
  {
   "fn": "风暴历程—文革中的人民解放军 下册（2）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/风暴历程—文革中的人民解放军 下册（2）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 47170600,
   "batch": "研究-风暴历程-下册"
  },
  {
   "fn": "风暴历程—文革中的人民解放军 下册（3）.pdf",
   "dest": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座/风暴历程—文革中的人民解放军 下册（3）.pdf",
   "category": "无产阶级专政下继续革命的理论与实践/文革研究/学者与讲座",
   "size": 79744437,
   "batch": "研究-风暴历程-下册"
  }
 ],
 "skipped": [
  {
   "fn": "内蒙文革风雷——一位造反派领袖的口述史.pdf",
   "size": 93404009,
   "reason": "already exists in MLMRL-Library target path"
  },
  {
   "fn": "张春桥：1949及其后（1）.pdf",
   "size": 74579331,
   "reason": "already exists in MLMRL-Library target path"
  },
  {
   "fn": "张春桥：1949及其后（2）.pdf",
   "size": 74089893,
   "reason": "already exists in MLMRL-Library target path"
  },
  {
   "fn": "文革史话（七部全集）（1）.pdf",
   "size": 48185301,
   "reason": "already exists in MLMRL-Library target path"
  },
  {
   "fn": "文革史话（七部全集）（2）.pdf",
   "size": 60152556,
   "reason": "already exists in MLMRL-Library target path"
  },
  {
   "fn": "清华文革“五十天”（1）.pdf",
   "size": 75995179,
   "reason": "already exists in MLMRL-Library target path"
  },
  {
   "fn": "清华文革“五十天”（2）.pdf",
   "size": 72815823,
   "reason": "already exists in MLMRL-Library target path"
  },
  {
   "fn": "青春无痕——一个造反派工人的十年文革（1）.pdf",
   "size": 80664984,
   "reason": "already exists in MLMRL-Library target path"
  },
  {
   "fn": "青春无痕——一个造反派工人的十年文革（2）.pdf",
   "size": 85000506,
   "reason": "already exists in MLMRL-Library target path"
  }
 ]
}

def check_endpoint(base):
    try:
        req = urllib.request.Request(base.rstrip('/') + '/api/whoami-v2', headers={'Authorization': 'Bearer ' + TOKEN, 'User-Agent': 'mlmrl-upload'})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode())
            return r.status == 200, data.get('name')
    except Exception as e:
        print('endpoint check failed:', base, repr(e), flush=True)
        return False, None

ENDPOINT = None
for cand in ['https://huggingface.co', 'https://hf-mirror.com']:
    ok, name = check_endpoint(cand)
    if ok:
        ENDPOINT = cand
        print('using endpoint', cand, 'user', name, flush=True)
        break
if not ENDPOINT:
    raise SystemExit('No HF endpoint reachable')
os.environ['HF_ENDPOINT'] = ENDPOINT
from huggingface_hub import HfApi, CommitOperationAdd
api = HfApi(endpoint=ENDPOINT, token=TOKEN)
info = api.dataset_info(REPO, token=TOKEN)
print('dataset head sha', info.sha, flush=True)

def list_existing(category):
    try:
        items = list(api.list_repo_tree(REPO, path_in_repo=category, repo_type='dataset', recursive=False, token=TOKEN))
    except Exception as e:
        s = str(e).lower()
        if '404' in s or 'not found' in s or 'does not exist' in s or 'remoteentrynotfound' in s:
            return set()
        raise
    out = set()
    for x in items:
        if getattr(x, 'size', None) is not None:
            out.add(x.path)
    return out

def download(item):
    fn = item['fn']
    dest = item['dest']
    size = item['size']
    local = os.path.join(DL_DIR, hashlib.sha1(dest.encode('utf-8')).hexdigest() + '.pdf')
    url = 'https://raw.githubusercontent.com/anftm/history/' + FORK_COMMIT + '/' + urllib.parse.quote(fn)
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=180) as r, open(local, 'wb') as f:
                shutil.copyfileobj(r, f, 1024 * 1024)
            got = os.path.getsize(local)
            with open(local, 'rb') as f:
                hdr = f.read(4)
            if got != size or hdr != b'%PDF':
                raise RuntimeError('size/header mismatch got=%s expected=%s hdr=%r' % (got, size, hdr))
            print('downloaded %d %s' % (got, fn), flush=True)
            return dest, local
        except Exception as e:
            print('download attempt %d failed %s: %r' % (attempt, fn, e), flush=True)
            try:
                os.remove(local)
            except OSError:
                pass
            if attempt == 3:
                raise
            time.sleep(3)

batches = {}
for it in PLAN['items']:
    batches.setdefault(it['batch'], []).append(it)
failures = []
for b in sorted(batches):
    items = batches[b]
    category = items[0]['category']
    print('=== batch %s | %s | %d files | %d bytes ===' % (b, category, len(items), sum(x['size'] for x in items)), flush=True)
    try:
        existing = list_existing(category)
        todo = [it for it in items if it['dest'] not in existing]
        for it in items:
            if it['dest'] in existing:
                print('skip existing', it['dest'], flush=True)
        if not todo:
            print('batch already present', b, flush=True)
            continue
        local_paths = {}
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(download, it) for it in todo]
            for fut in as_completed(futs):
                dest, local = fut.result()
                local_paths[dest] = local
        ops = [CommitOperationAdd(path_in_repo=it['dest'], path_or_fileobj=local_paths[it['dest']]) for it in todo]
        res = api.create_commit(repo_id=REPO, repo_type='dataset', operations=ops,
                                commit_message='Add %d book(s): %s' % (len(ops), b),
                                token=TOKEN, num_threads=4)
        print('commit', getattr(res, 'commit_url', None), getattr(res, 'oid', None), flush=True)
        existing2 = list_existing(category)
        missing = [it['dest'] for it in todo if it['dest'] not in existing2]
        if missing:
            raise RuntimeError('commit finished but files missing: %r' % missing)
        for local in local_paths.values():
            try:
                os.remove(local)
            except OSError:
                pass
        print('batch ok', b, flush=True)
    except Exception as e:
        print('BATCH FAILED', b, repr(e), flush=True)
        traceback.print_exc()
        failures.append(b)

print('ALL DONE failures=%r' % failures, flush=True)
if failures:
    sys.exit(1)
