p = r'<scratch>\lp2b2\r4a\s_figures_r4a.m'
t = open(p, encoding='utf-8').read()
reps = [(r"xlabel('розмір: \frac{1}{2} ln(A_в / A_м)','Interpreter','tex');", r"xlabel('розмір: 0,5 ln(A_{в}/A_{м})');"),
        (r"ylabel('форма: ln(s_в / s_м)');", r"ylabel('форма: ln(s_{в}/s_{м})');"),
        (r"dd=linspace(0,20,100);for g=[1.12 1.10 1.08],plot(dd,min(6,0.4+(g-1)*dd),'k-','LineWidth',1.4-(1.12-g)*20);end",
         r"fm=G.meshes.E2.modelFitted;dd=linspace(0,20,100);lw=[2 1.4 .8];gs=[1.12 1.10 1.08];for q=1:3,plot(dd,fm.kappa*min(6,0.4+(gs(q)-1)*dd/fm.c),'k-','LineWidth',lw(q));end"),
        (r"title('Профіль розміру в сліді і модель 0,4 + (g−1)d');text(14,2.15,'g = 1,12');text(14,1.65,'g = 1,08');",
         r"title({'Профіль розміру в сліді;','модель \kappa(0,4 + (g-1)d/c): g = 1,12 / 1,10 / 1,08'});")]
for a, b in reps:
    assert t.count(a) == 1, a[:60]
    t = t.replace(a, b)
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('ok')
