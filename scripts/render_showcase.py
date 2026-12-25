"""Build README figures and an animated replay of real CLI output on fixtures.

Optional authoring dependencies: Pillow, matplotlib. Not required by core tools.
Run from repository root. Figures are illustrative, NOT real model benchmarks.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from showcase_transcript import public_stdout

from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
BG = '#0d1729'
CARD = '#17253c'
INK = '#edf4ff'
MUTED = '#afc1da'
TEAL = '#53d9bf'
BLUE = '#7b9fff'
RED = '#f68e99'


def font(size, path):
    return ImageFont.truetype(str(path), size)


def canvas(title, subtitle, path, height=640):
    im = Image.new('RGB', (1200, height), BG)
    d = ImageDraw.Draw(im)
    d.text((48, 30), title, font=font(34,path), fill=INK)
    d.text((48, 85), subtitle, font=font(17,path), fill=MUTED)
    return im, d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font', type=Path, required=True, help='Readable Latin .ttf/.ttc font, e.g. Arial or DejaVu Sans')
    args = parser.parse_args()
    assets = ROOT/'assets'
    assets.mkdir(exist_ok=True)
    im,d=canvas('Your algorithm engineering assistant','From a real-world problem to an executable, verifiable solution.',args.font,400)
    for x,small,big in [(48,'01  UNDERSTAND','Define the problem'),(424,'02  ENGINEER','Test and iterate'),(800,'03  VALIDATE','Verify the result')]:
        d.rounded_rectangle((x,165,x+350,295),radius=18,fill=CARD)
        d.text((x+22,187),small,font=font(16,args.font),fill=TEAL)
        d.text((x+22,222),big,font=font(26,args.font),fill=INK)
    d.text((48,345),'ALGO ENGINEER LOOP  /  Agent workflow + executable analysis tools',font=font(16,args.font),fill=MUTED)
    im.save(assets/'assistant-hero.png',optimize=True)

    im,d=canvas('Start with a problem, not a model name','Illustrative task framing by the host Agent; three vision examples.',args.font,650)
    headings=['Real-world requirement','Algorithmic task','Acceptance criteria']
    for x,h in zip([48,424,800],headings): d.text((x,145),h,font=font(23,args.font),fill=TEAL)
    examples=[['Wrong icons in dark scenes','Detection / class confusion','False positives, coverage'],['Readings jump unexpectedly','OCR + temporal diagnosis','String errors, blanks, latency'],['Read health bars quickly','Localization + regression','Max error, p95, memory']]
    for j,example in enumerate(examples):
        y=203+j*115
        for x,t in zip([48,424,800],example):
            d.rounded_rectangle((x,y,x+350,y+84),radius=12,fill=CARD)
            d.text((x+18,y+28),t,font=font(22,args.font),fill=INK)
    d.text((48,590),'Inspect data, existing code and runtime before choosing rules, training or deployment fixes.',font=font(19,args.font),fill=MUTED)
    im.save(assets/'requirement-map.png',optimize=True)

    # Run the actual tools. Persist exact requests, reports and normalized CLI output for reproducibility.
    with tempfile.TemporaryDirectory(prefix='algo-showcase-') as temp:
        work=Path(temp)
        rows=[]
        for i in range(200):
            high=i<100
            rows.append(dict(id=str(i),group=f'video-{i%4}',split='val',confidence=.95 if high else .55,
                             correct=(i%50!=0) if high else (i%5!=0),label_sha256='fixture-label'))
        domain=[]
        for name,counts,errors in [('real',[80,20],[24,1]),('synthetic',[20,80],[1,4])]:
            for sl,n,err in zip(['dark','bright'],counts,errors):
                for i in range(n):domain.append(dict(id=f'{name}-{sl}-{i}',group=name,split='val',domain=name,slice=sl,correct=i>=err))
        requests={
            'select':{'records':rows,'budget':12},
            'domain-gap':{'records':domain},
            'calibrate':{'records':rows,'max_error_rate':.08,'min_accepted':50,'min_coverage':.4},
            'gate':{'metrics':{'f1':.94,'latency_p95_ms':12},'rules':{'f1':{'direction':'min','limit':.9},'latency_p95_ms':{'direction':'max','limit':10}}},
        }
        reports,transcript={},[]
        for name,data in requests.items():
            request=work/f'{name}.json'; output=work/f'{name}.report.json'
            request.write_text(json.dumps(data),encoding='utf-8')
            result=subprocess.run([sys.executable,str(ROOT/'scripts/optimization.py'),name,'--input',str(request),'--output',str(output)],capture_output=True,text=True,encoding='utf-8')
            if result.returncode not in (0,2):raise RuntimeError(result.stderr+result.stdout)
            reports[name]=json.loads(output.read_text(encoding='utf-8'))
            transcript.append({'command':name,'exit_code':result.returncode,'stdout':public_stdout(result.stdout, name, reports[name])})
        (assets/'showcase-evidence.json').write_text(json.dumps({'kind':'constructed_fixture_not_benchmark','requests':requests,'reports':reports,'transcript':transcript},ensure_ascii=False,indent=2),encoding='utf-8')

    plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#f5f8fc','axes.facecolor':'#ffffff','axes.titleweight':'bold','font.size':11})
    fig,axs=plt.subplots(1,3,figsize=(15,4.7),layout='constrained')
    fig.suptitle('Optimization reports | Constructed fixtures, not model benchmarks',fontsize=17,fontweight='bold')
    slices=reports['domain-gap']['slices']
    xs=list(range(len(slices)))
    axs[0].bar([x-.18 for x in xs],[s['real_n'] for s in slices],.36,label='Real-domain fixture',color='#5579d5')
    axs[0].bar([x+.18 for x in xs],[s['synthetic_n'] for s in slices],.36,label='Synthetic-domain fixture',color='#2fa890')
    axs[0].set(xticks=xs,xticklabels=[s['slice'] for s in slices],ylabel='Sample count',title='01 / Find coverage gaps')
    axs[0].legend(fontsize=8)
    curve=reports['calibrate']['risk_coverage_curve']
    axs[1].plot([r['coverage']*100 for r in curve],[r['error_rate']*100 for r in curve],'-o',label='Observed error',color='#5579d5')
    axs[1].plot([r['coverage']*100 for r in curve],[r['wilson_upper_95']*100 for r in curve],'--o',label='Wilson upper 95%',color='#c47655')
    axs[1].axhline(8,color='#b65868',linestyle=':',label='Requested max: 8%')
    axs[1].set(xlabel='Retained samples (%)',ylabel='Error rate (%)',title='02 / Balance risk & coverage',ylim=(0,25))
    axs[1].legend(fontsize=8)
    checks=reports['gate']['checks']
    axs[2].axis('off');axs[2].set_title('03 / Enforce every constraint')
    for j,c in enumerate(checks):
        color='#258c75' if c['passed'] else '#bc5264'
        axs[2].text(.05,.74-j*.30,('PASS' if c['passed'] else 'FAIL')+'  '+c['metric'],fontsize=15,fontweight='bold',color=color,transform=axs[2].transAxes)
        axs[2].text(.05,.63-j*.30,f"observed {c['value']} | limit {c['limit']}",fontsize=12,transform=axs[2].transAxes)
    axs[2].text(.05,.1,'Decision: reject candidate',fontsize=13,fontweight='bold',transform=axs[2].transAxes)
    fig.savefig(assets/'optimization-reports.png',dpi=135);plt.close(fig)

    fig,ax=plt.subplots(figsize=(12,3.8),layout='constrained')
    target=10000;counts=[500,1000,2000,4000,8000,10000]
    ax.bar(range(6),counts,color=['#a6bddf']*5+['#279b87'])
    ax.axhline(target,color='#263c59',linestyle='--',label='Declared full-pool target')
    for i,n in enumerate(counts):ax.text(i,n+220,f'{n:,}',ha='center',fontsize=12)
    ax.set(xticks=list(range(6)),xticklabels=[f'R{i:02d}' for i in range(6)],ylim=(0,12000),ylabel='Unique reviewed development IDs',title='Coverage contract | Illustrative schedule, not a completed training run')
    ax.legend(loc='upper left');fig.savefig(assets/'coverage-schedule.png',dpi=135);plt.close(fig)

    # Animated presentation of actual command results; not a desktop screen recording.
    steps=[
      ('Your requirement','Fix dark-scene icon errors; keep inference below 10 ms.','Illustrative requirement. All commands below use constructed fixtures.'),
      ('01  select',f"Selected {reports['select']['selected_count']} samples for review",'Balance video groups and rank uncertainty; exclude the frozen test set.'),
      ('02  domain-gap',f"Slice distribution total variation = {reports['domain-gap']['slice_distribution_total_variation']:.2f}",'The fixture has more dark real-domain samples than synthetic ones.'),
      ('03  calibrate',f"Threshold {reports['calibrate']['selected']['threshold']:.2f} | Retained coverage {reports['calibrate']['selected']['coverage']:.0%}",'Check both the upper risk bound and the minimum retained coverage.'),
      ('04  gate','Quality passes. Latency 12 ms > 10 ms: reject candidate.','Actual exit code 2: quality gains cannot cancel a latency violation.'),
      ('A traceable next step','Keep the reports. Diagnose latency. Design the next experiment.','Reports include input and tool SHA-256 hashes; no training results are claimed.')]
    frames=[]
    for i,(title,line,detail) in enumerate(steps):
        im,d=canvas('Requirement > Algorithm > Analysis > Decision','Actual CLI output replay | Constructed fixtures | Not a screen recording or model benchmark',args.font,500)
        d.rounded_rectangle((48,145,1152,405),radius=18,fill=CARD)
        d.text((76,172),title,font=font(27,args.font),fill=TEAL)
        d.text((76,235),line,font=font(26,args.font),fill=INK)
        d.text((76,305),detail,font=font(20,args.font),fill=MUTED)
        for j in range(6):d.rounded_rectangle((48+j*185,448,215+j*185,454),radius=3,fill=TEAL if j<=i else CARD)
        frames.append(im.quantize(colors=96))
    frames[0].save(assets/'assistant-demo.gif',save_all=True,append_images=frames[1:],duration=[2600]*6,loop=0,optimize=True,disposal=2)
    frames[3].convert('RGB').save(assets/'demo-poster.png',optimize=True)
    print('Generated hero, requirement map, report charts, coverage diagram, CLI replay and evidence.')


if __name__ == '__main__':
    main()
