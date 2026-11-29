% LP2-B1-S11: Ukrainian figures from the INDEPENDENT audit (LP2B1S11_AUDIT_v2.json) and the raw history / terminal polylines.
% Read-only on the repository; writes only to the scratch figures folder. No FEM, no mesh.
rd='<scratch>\lp2b1s11run';
fo=fullfile(rd,'figures');if ~isfolder(fo),mkdir(fo);end
A=jsondecode(fileread(fullfile(rd,'verify','LP2B1S11_AUDIT_v2.json')));E=A.science.evolution;S11=A.science.S11;S12=A.science.S12;
IX=jsondecode(fileread(fullfile(rd,'verify','raw_hist','RAW_INDEX.json')));
cases={'H','stiff13','soft2','soft1'};lab={'H (однорідна матриця)','stiff13 (кільця 1,3; E_к/E_м = 2)','soft2 (кільце 2; E_к/E_м = 0.5)','soft1 (кільце 1; E_к/E_м = 0.5)'};
col=[0 0 0;0 0.447 0.741;0.466 0.674 0.188;0.85 0.325 0.098];mk={'o','s','^','d'};
set(groot,'defaultAxesFontName','Arial','defaultTextFontName','Arial','defaultAxesFontSize',10);
col_s=@(c)arrayfun(@(r)r.s_mm,E.(c));
% ---------------------------------------------------------------- 1 relative contrast F_G and its step increments
f=figure('Units','centimeters','Position',[2 2 16 15],'Color','w');
subplot(3,1,[1 2]);hold on;grid on;box on
for k=2:4,c=cases{k};s=col_s(c);F=arrayfun(@(r)r.F_G,E.(c));plot(s,100*F,['-' mk{k}],'Color',col(k,:),'MarkerFaceColor','w','LineWidth',1.2,'DisplayName',lab{k});end
s=col_s('soft1');F=arrayfun(@(r)r.F_G,E.soft1);plot(s(end),100*F(end),'d','MarkerSize',9,'MarkerFaceColor',col(4,:),'Color',col(4,:),'DisplayName','soft1 S11 (новий розв’язок, 0.40 мм)');
yline(0,'k:','HandleVisibility','off');ylabel('F_G = (G - G_H)/G_H, %');
ylim([-15 23]);legend('Location','northwest','FontSize',8);title('Відносний контраст швидкості вивільнення енергії відносно H');
text(s(end)-1,100*F(end)+1.4,sprintf('%+.3f %%',100*F(end)),'HorizontalAlignment','right','Color',col(4,:));
Fs=arrayfun(@(r)r.F_G,E.stiff13);text(s(end)-1,100*Fs(end)-1.4,sprintf('%+.3f %%',100*Fs(end)),'HorizontalAlignment','right','Color',col(2,:));
subplot(3,1,3);hold on;grid on;box on
for k=2:4,c=cases{k};s=col_s(c);F=arrayfun(@(r)r.F_G,E.(c));sm=(s(1:end-1)+s(2:end))/2;plot(sm,100*diff(F),['-' mk{k}],'Color',col(k,:),'MarkerFaceColor','w','LineWidth',1.1,'HandleVisibility','off');end
yline(0,'k:');xlabel('Довжина тріщини s, мм');ylabel('\DeltaF_G за крок, в.п.');title('Приріст F_G на кожному кроці 4 мм');
exportgraphics(f,fullfile(fo,'LP2B1S11_F_G_ua.pdf'),'ContentType','vector');exportgraphics(f,fullfile(fo,'LP2B1S11_F_G_ua.png'),'Resolution',200);close(f)
% ---------------------------------------------------------------- 2 lateral offset from H, mixity, MTS angle
f=figure('Units','centimeters','Position',[2 2 16 18],'Color','w');
subplot(3,1,1);hold on;grid on;box on
for k=2:4,c=cases{k};plot(col_s(c),arrayfun(@(r)r.lateralOffsetFromH_mm,E.(c)),['-' mk{k}],'Color',col(k,:),'MarkerFaceColor','w','LineWidth',1.2,'DisplayName',lab{k});end
yline(0,'k:','HandleVisibility','off');ylim([-0.45 0.95]);ylabel('Бічне зміщення від H, мм');legend('Location','northwest','FontSize',8);
title('Зміщення вершини по нормалі до траєкторії H (+ = далі від кільця 1)');
subplot(3,1,2);hold on;grid on;box on
for k=1:4,c=cases{k};plot(col_s(c),1e3*arrayfun(@(r)r.KIIoverKI,E.(c)),['-' mk{k}],'Color',col(k,:),'MarkerFaceColor','w','LineWidth',1.2,'DisplayName',lab{k});end
ylim([0 26]);ylabel('10^3 K_{II}/K_I');legend('Location','northeast','FontSize',8,'NumColumns',2);title('Змішаність мод (S0, s = 25.4 мм: 103–119, поза шкалою)');
subplot(3,1,3);hold on;grid on;box on
for k=1:4,c=cases{k};plot(col_s(c),arrayfun(@(r)r.MTS_deg,E.(c)),['-' mk{k}],'Color',col(k,:),'MarkerFaceColor','w','LineWidth',1.2,'HandleVisibility','off');end
ylim([-2.2 0]);xlabel('Довжина тріщини s, мм');ylabel('\theta_{MTS}, град');title('Локальний кут MTS (S0: від -12.6 до -11.0 град, поза шкалою)');
exportgraphics(f,fullfile(fo,'LP2B1S11_offset_mixity_mts_ua.pdf'),'ContentType','vector');exportgraphics(f,fullfile(fo,'LP2B1S11_offset_mixity_mts_ua.png'),'Resolution',200);close(f)
% ---------------------------------------------------------------- 3 trajectories to S11, four S12 candidates (information only), guide circles
f=figure('Units','centimeters','Position',[2 2 19 21],'Color','w');
cen=[152.4 69.85];th=linspace(0,2*pi,720);
subplot(2,1,1);hold on;grid on;box on;axis equal
plot(cen(1)+19.05*cos(th),cen(2)+19.05*sin(th),'Color',[0.5 0.5 0.5],'LineWidth',1.0,'DisplayName','кільце 1 (R = 19.05 мм)');
plot(cen(1)+6.35*cos(th),cen(2)+6.35*sin(th),'Color',[0.5 0.5 0.5],'LineStyle','--','DisplayName','отвір 1 (R = 6.35 мм)');
for k=1:4,c=cases{k};P=rdf(rd,IX,sprintf('hist_%s_S11_poly',c));plot(P(:,1),P(:,2),['-' mk{k}],'Color',col(k,:),'MarkerFaceColor','w','MarkerSize',4,'LineWidth',1.1,'DisplayName',lab{k});end
for k=1:4,c=cases{k};t=S12.(c).S12tip_mm(:).';p=S11.(c).tip_mm(:).';plot([p(1) t(1)],[p(2) t(2)],':','Color',col(k,:),'LineWidth',1.5,'HandleVisibility','off');
 plot(t(1),t(2),'x','Color',col(k,:),'MarkerSize',8,'LineWidth',1.4,'HandleVisibility','off');end
plot(nan,nan,'k:x','DisplayName','S12: лише прогноз (без сітки й розв’язку)');
xlim([96 176]);ylim([38 98]);xlabel('x, мм');ylabel('y, мм');legend('Location','eastoutside','FontSize',7.5);
title('(а) Траєкторії до s = 69.4 мм і чотири інформаційні кандидати S12');
subplot(2,1,2);hold on;grid on;box on;axis equal
plot(cen(1)+19.05*cos(th),cen(2)+19.05*sin(th),'Color',[0.35 0.35 0.35],'LineWidth',1.6,'DisplayName','кільце 1');
for k=1:4,c=cases{k};t=S12.(c).S12tip_mm(:).';plot(t(1)+15*cos(th),t(2)+15*sin(th),'-','Color',col(k,:),'LineWidth',0.9,'HandleVisibility','off');
 plot(t(1),t(2),'x','Color',col(k,:),'MarkerSize',8,'LineWidth',1.4,'HandleVisibility','off');
 g=S12.(c).guideRingGap_mm(1);d=S12.(c).segmentToRingPolygon_mm(1);
 plot(nan,nan,'-x','Color',col(k,:),'DisplayName',sprintf('%s: зазор напрямного кола %+.3f мм; вершина–кільце %.2f мм',c,g,d));end
xlim([118 140]);ylim([60 80]);xlabel('x, мм');ylabel('y, мм');legend('Location','southwest','FontSize',7.5);
title({'(б) Напрямні кола R = 15 мм навколо вершин S12','(сіткове обмеження, не фізичний контакт; запобіжник: зазор \geq 1 мм)'});
exportgraphics(f,fullfile(fo,'LP2B1S11_trajectories_S12_ua.pdf'),'ContentType','vector');exportgraphics(f,fullfile(fo,'LP2B1S11_trajectories_S12_ua.png'),'Resolution',200);close(f)
fprintf('FIGURES done %s\n',fo);
function P=rdf(rd,IX,name)
k=find(strcmp({IX.file},[name '.f64']));assert(numel(k)==1,name);fid=fopen(fullfile(rd,'verify','raw_hist',IX(k).file),'r','l');x=fread(fid,inf,'float64');fclose(fid);
P=reshape(x,IX(k).shape(:).');
end
