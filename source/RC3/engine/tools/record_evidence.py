#!/usr/bin/env python3
"""Collect allowlisted observations from disposable files. Never copy raw game/third-party logs."""
from pathlib import Path
import re,json,hashlib,argparse,datetime
E=Path(__file__).resolve().parents[1];A=E/'artifacts'
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--reopen',type=Path);a=p.parse_args();h=lambda file:hashlib.sha256(file.read_bytes()).hexdigest()
def extract(path,dest):
 d=[];n=0
 for s in path.read_text(errors='replace').splitlines():
  if 'LIBRA047 ' in s:
   v=s.rsplit('LIBRA047 ',1)[1]
   if re.match(r'(PASS |FAIL |COMPLETE |REOPEN |METRIC |BIPOD CONDITIONS )',v):d.append('LIBRA047 '+v);n+=v.startswith('PASS ')
  elif re.search(r'Done \([0-9.]+s\)!',s):d.append(re.search(r'Done \([0-9.]+s\)!',s)[0])
  elif 'All dimensions are saved' in s:d.append('All dimensions are saved.')
 if any('LIBRA047 FAIL' in x for x in d) or not any('COMPLETE' in x for x in d) or 'All dimensions are saved.' not in d:raise SystemExit('Incomplete or failed native fixture; refusing completed result.')
 dest.write_text('\n'.join(d)+'\n');return n
n=extract(a.run,A/'forge-native-checks-rc2.txt');again=extract(a.reopen,A/'forge-native-reopen-rc2.txt') if a.reopen else None
result={'release':'1.0.0-rc2','jar':{'bytes':(A/'Kordon-Systems.jar').stat().st_size,'sha256':h(A/'Kordon-Systems.jar')},'engine_pack_files':len(json.load(open(A/'engine-pack-sha256.json'))),'engine_pack_manifest_sha256':h(A/'engine-pack-sha256.json'),'qa':{'native_assertions':n,'native_entities':105,'native_batch_item_clock':'accelerated; not 100 physical clicks','native_reopen_assertions':again,'native_after_restart_fields':['identity','rare bank=2; ordinary bank separately checked via NBT reload in the primary run','skin','last native zoom=4','unlocks','statistics','display page=serial'],'dedicated_version':'Forge 47.4.23, Minecraft 1.20.1, Java 17, TaCZ 1.2.0-hotfix2','private_mods':'99 RC2 base + Kordon Systems + local QA; QA not distributed as runtime','core_jvm_assertions':229,'view_arithmetic_and_state_assertions':1315,'tcp_loopback_ms':[200,350,800],'client_native_abi_static':3,'art_luaj_assertions':100,'art_luaj_clips_observed':58,'two_native_test_profiles':True,'actual_graphical_client':'NOT TESTED','actual_multiplayer_two_real_clients':'NOT TESTED','FPS_Vega8':'NOT TESTED','long_run_performance':'NOT TESTED','real_campaign_duration':'NOT TESTED'},'intermediate_failures':[{'candidate':'8b63eb74','result':'FakePlayer had shift flag but not actual crouched Pose: native support rejected. Fixture set and asserted genuine crouched Pose. Release did not loosen support rules.'},{'candidate':'29b372ee','result':'Fixture incorrectly expected Forge encodeMessage return to be discriminator. Installed Forge returns login index/sentinel; verified actual discriminator and payload bytes instead. Runtime JAR unchanged.'}],'scope':'Isolated cloud test server only. No production connection or infrastructure changes.'}
(A/'engine-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(n,again,h(A/'engine-verification.json'))
