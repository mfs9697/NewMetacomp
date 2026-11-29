p = r'<scratch>\lp2b2\r4a\s_figures_r4a.m'
t = open(p, encoding='utf-8').read()
reps = [(r"p=G.meshes.(all7{k}).model.predictedT3;", r"p=G.meshes.(all7{k}).modelFitted.predictedT3;"),
        (r"b=bar(pt/1000);yline(40,'r--','бюджет 40 000');set(gca,'XTickLabel',strrep(all7,'_','\_'),'XTickLabelRotation',35);ylabel('прогноз T3, тис.');legend({'Hgrad 1,12','1,10 (рекомендовано)','1,08'},'FontSize',7,'Location','northwest');title('Прогноз кількості елементів');ylim([25 46]);",
         r"b=bar(pt/1000);yline(40,'r--');text(.6,40.6,'бюджет 40 000','Color','r','FontSize',7);set(gca,'XTick',1:numel(all7),'XTickLabel',strrep(all7,'_','\_'),'XTickLabelRotation',35);ylabel('прогноз T3, тис. (підігнана модель)');legend({'Hgrad 1,12','1,10 (рекомендовано)','1,08'},'FontSize',7,'Location','southoutside','NumColumns',3);title('Прогноз кількості елементів');ylim([25 46]);")]
for a, b in reps:
    assert t.count(a) == 1, a[:60]
    t = t.replace(a, b)
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('ok')
