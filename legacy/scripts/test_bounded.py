"""Synthetic CLI controls. No real project, model, customer or launch."""
import os, sys, tempfile, subprocess, json
from pathlib import Path

s='https://example.com/listing/pricing-templates'
v='https://example.com/help/digital-listings'
card=dict(source=s,venue=v,slot='sole-active',channel='reachable',behavior='paid-category',free_exact=False,private_only=True,risk='bounded',new_spend_cents=0,
 buyer_problem='Home bakers need prices after actual yield changes',observed_behavior='Seven recipe pricing templates show 236 item reviews',
 offer='Twelve dollar one time batch cost app',access='Test fixture assumes authorized marketplace ZIP delivery',
 alternative='An offline first purchase for sellers without spreadsheets',
 reuse='Adapt existing cost inputs and rounding',qa_test='Test twelve and ten units against exact cent calculations',
 maintenance_plan='Local app with no hosted accounts, stop at cap',rollback='Retire private bundle without affecting current users',
 sales_test='Measure distinct settled orders after launch and count visits separately')
for key,n in dict(build=90,qa=60,owner=10,maintenance90=30).items():
 card[key+'_minutes']=n;card[key+'_used']=0

def test_private_route():
 import forge_state as fs
 label = "software"
 exe=Path(__file__).with_name("forge_state.py").resolve()
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp);state=root/'FORGE-STATE.md';folder=root/'validation'
  folder.mkdir()
  st=fs.blank("control","software","full")
  st["human"]=[dict(stage="0A",who="owner",passes=True,said="Test fixture for owner intake only",when="2026-12-22",how="fixture")]
  for k in ("G","H","0","0A"):
   st["gates"][k]["state"]="n/a" if k=="H" else "pass"
  st["parked"]={"reason":"fixture"}
  fs.save(str(root),st,"",str(state))
  for doc in ("G-gtm-roadmap","00-idea","01-expert-panel","02-cep-external-signal","04-refutation","06-gap-map"):
   (folder/(doc+".md")).write_text("## Kill criteria\nSynthetic fixture only.\n## Intended use\n"+"Home bakers buy tools to calculate a sustainable price per sellable unit. "*6)
  def run(*a):
   return subprocess.run([str(exe),'run',*a],env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),cwd=root,capture_output=True,text=True,timeout=8)
  def check(token,ok,*args):
   r=run(*args)
   assert token in r.stdout and (r.returncode==0)==ok,(label,r.returncode,r.stdout[:650],r.stderr[:360])
  dry=('--dry-run','--until','1')
  check('03-synth-survey-report',True,*dry)
  (folder/'05-verdict.md').write_text('# PRIVATE BUILD EXPERIMENT\nDelivery mode: web\nOthers lose: Native installation and remote accounts add unnecessary setup for a calculator.\n')
  for name,link in [('02-cep-external-signal.md',s),('G-gtm-roadmap.md',v)]:
   with (folder/name).open('a') as f:f.write('\nFixture reference '+link+'\n')
  (folder/'04-private-review.md').write_text('# Private scope supported\nTEST ONLY. The reviewed calculator fixture permits the private risk test under assumed channel access and sole occupancy. No public traffic is established. Stop on incorrect cents or data loss. No launch.')
  def save(**fields):(folder/'05-bounded.json').write_text(json.dumps(dict(card,**fields)))
  save();check('unparked',False,*dry)
  import re
  state.write_text(re.sub(r'^parked: .*$', 'parked: null', state.read_text(),flags=re.M))
  before=state.read_bytes()
  for token,change in [('HOLD',dict(behavior='synthetic')),('HOLD',dict(slot='occupied')),('HOLD',dict(channel='unknown')),('DON',dict(channel='unreachable')),('DON',dict(free_exact=True,switch_supported=False,offer='Yarn stash reservations and export already available for free')),('HOLD',dict(new_spend_cents=25)),('HOLD',dict(build_used=90)),('HOLD',dict(qa_minutes=0)),('DON',dict(risk='unbounded')),('HOLD',dict(behavior='free-install')),('HOLD',dict(qa='failed')),('HOLD',dict(delivery='failed')),('HOLD',dict(behavior='modeled-fees'))]:
   save(**change);check(token,False,*dry)
  review=folder/'04-private-review.md'
  original=review.read_text()
  review.write_text(original.replace('Private scope supported','Private experiment reviewed'))
  (folder/'00-score.md').write_text('Synthetic fixture. '+original)
  trial=dict(build_test=True, scores=dict(pain=2,spend=2,frequency=2,gap=1,economics=2),
             autonomous_delivery=True, sensitive_data=False, compute_budget_cents=0,
             experiment='Test correction and reload on a first menu and stop on duplicate work',
             price_cents=900,unit_cost_cents=285,fixed_cost_cents=3000,qualified_visits90=700,
             conversion_bps=200,blocker='none')
  save(**trial);check('PRIVATE BUILD EXPERIMENT',True,*dry)
  implicit = dict(trial)
  del implicit["build_test"]
  save(**implicit);check('PRIVATE BUILD EXPERIMENT',True,*dry)
  save(**dict(implicit,build_test=False));check('HOLD',False,*dry)
  save(**dict(implicit,blocker='concrete'));check('DON',False,*dry)
  print('PASS scored default, explicit legacy and default veto')
  for change in [dict(scores=dict(trial['scores'],gap=0)),dict(scores=dict(trial['scores'],gap=2,spend=1)),
                 dict(scores=dict(trial['scores'],gap=True)),dict(qualified_visits90=649),dict(conversion_bps=10001),
                 dict(unit_cost_cents=900),dict(fixed_cost_cents=3611),dict(fixed_cost_cents=-1),dict(blocker='unknown'),
                 dict(sensitive_data=True),dict(compute_budget_cents=1),dict(autonomous_delivery=False),
                 dict(behavior='observed-costly-workaround'),dict(channel='unknown'),dict(build_test=1)]:
   save(**dict(trial,**change));check('HOLD',False,*dry)
  save(**dict(trial,blocker='concrete'));check('DON',False,*dry)
  save(**dict(trial,free_exact=True,switch_supported=False));check('DON',False,*dry)
  save(**dict(trial,fixed_cost_cents=3610));check('PRIVATE BUILD EXPERIMENT',True,*dry)
  review.write_text(original)
  print('PASS nine threshold, exact $50, uncertainty, independent veto, free equivalence and safeguards')
  save();check('PRIVATE BUILD EXPERIMENT',True,*dry)
  assert before==state.read_bytes()
  check('PRIVATE BUILD EXPERIMENT',True,'--until','1')
  after=state.read_bytes()
  assert b'PRIVATE BUILD EXPERIMENT' in after and b'"S": {"state": "pending"' in after
  check('already recorded',True,*dry)
  r=run('--dry-run'); assert r.returncode==2 and r.stdout and state.read_bytes()==after,(r.stdout,r.stderr)
  save(slot='occupied');check('HOLD',False,*dry)
  print('PASS',label,'legacy, 13 negatives, private without panel, record, cold resume, spec stop, lost slot')

  save()
  check('private boundary',False,'--dry-run','--until','5')
  (folder/'05-bounded.json').rename(folder/'old.json')
  check('HOLD',False,*dry)


if __name__ == "__main__":
 test_private_route()
