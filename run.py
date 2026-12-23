import yaml
from ffbot.dashboard import build
from ffbot.supervisor import Supervisor

cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))
layout = yaml.safe_load(open("layout.yaml", encoding="utf-8"))
sup = Supervisor(cfg, layout)
build(sup).run(host="0.0.0.0", port=5000, debug=False, threaded=True)
