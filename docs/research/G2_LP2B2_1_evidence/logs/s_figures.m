% LP2-B2.1 Ukrainian figures from the frozen candidates, the analytic design records and the independent sweep (read-only; no mesh).
ex='<repo>';O=fullfile(ex,'outputs','g2_lp2b2_1_v1');
fo='<scratch>\lp2b2\figures';
DR=jsondecode(fileread(fullfile(O,'wp1_design_v1','DESIGN_RECORDS.json')));DI=jsondecode(fileread(fullfile(O,'wp1_design_independent_v1','LP2B2_DESIGN_INDEPENDENT.json')));
IX=jsondecode(fileread(fullfile(O,'wp0_freeze_v1','raw','RAW_INDEX.json')));
cases={'H','stiff13','soft2','soft1'};lab={'H (000)','stiff13 (101)','soft2 (010)','soft1 (100)'};
col=[0 0 0;0 0.447 0.741;0.466 0.674 0.188;0.85 0.325 0.098];
set(groot,'defaultAxesFontName','Arial','defaultTextFontName','Arial','defaultAxesFontSize',9);
c1=[152.4 69.85];th=linspace(0,2*pi,1000);
% ---------------------------------------------------------------- 1 the four envelopes
f=figure('Units','centimeters','Position',[2 2 18 17],'Color','w');
for k=1:4
 subplot(2,2,k);hold on;axis equal;box on;grid on
 P=rdf(O,IX,[cases{k} '_S12_poly']);E=DR.cases.(cases{k}).envelope;tip=P(end,:);
 fill(c1(1)+19.05*cos(th),c1(2)+19.05*sin(th),[.85 .85 .85],'EdgeColor',[.35 .35 .35],'LineWidth',1.1);
 fill(c1(1)+6.35*cos(th),c1(2)+6.35*sin(th),'w','EdgeColor',[.35 .35 .35]);
 plot(tip(1)+15*cos(th),tip(2)+15*sin(th),'--','Color',[.6 .1 .1],'LineWidth',.9);
 B=boundary(E);plot(B(:,1),B(:,2),'-','Color',col(4,:)*0+[0 .3 .7],'LineWidth',1.6);
 plot(P(:,1),P(:,2),'k-','LineWidth',1.2);plot(P(2:end-1,1),P(2:end-1,2),'k.','MarkerSize',7);
 x=DR.cases.(cases{k}).info.centrelineCrossing.point;plot(x(1),x(2),'o','Color',[.8 0 0],'MarkerSize',6,'LineWidth',1.3);
 g=DR.cases.(cases{k}).legacyGuardGap_mm(1);
 title(sprintf('%s: зазор напрямного кола %+.3f мм',lab{k},g));xlim([95 178]);ylim([40 100]);xlabel('x, мм');ylabel('y, мм');
 if k==1
  legend({'кільце 1 (фізичний контур)','отвір 1','старе напрямне коло R = 15 мм','спільна оболонка (b = 1 мм)','траєкторія S0–S12','вершини ламаної','перетин берега з оболонкою'}, ...
   'Orientation','horizontal','NumColumns',4,'FontSize',7,'Position',[0.08 0.005 0.84 0.05]);
 end
end
sgtitle('Спільна оболонка згущення: опукла оболонка D(T,16) і D(c_1,20.05) для чотирьох кандидатів S12','FontSize',10);
exportgraphics(f,fullfile(fo,'LP2B2_envelopes_ua.pdf'),'ContentType','vector');exportgraphics(f,fullfile(fo,'LP2B2_envelopes_ua.png'),'Resolution',200);close(f)
% ---------------------------------------------------------------- 2 the degenerate crossing (H), two zoom levels
f=figure('Units','centimeters','Position',[2 2 18 10.5],'Color','w');
P=rdf(O,IX,'H_S12_poly');tip=P(end,:);inf_=DR.cases.H.info;v=P(10,:);   % polyline vertex at s = 57.4 mm (index 10)
w=.02;tt=diff(P);tt=tt./vecnorm(tt,2,2);nn=[-tt(:,2),tt(:,1)];
for z=1:2
 subplot(1,2,z);hold on;axis equal;box on;grid on
 L=[2.5 .06];L=L(z);
 a=atan2(v(2)-tip(2),v(1)-tip(1));aa=linspace(a-L/16*1.5,a+L/16*1.5,400);
 plot(tip(1)+16*cos(aa),tip(2)+16*sin(aa),'-','Color',[0 .3 .7],'LineWidth',1.6);
 for s=[-1 1]
  plot(P(9:11,1)+s*w*nn([9 9 10],1),P(9:11,2)+s*w*nn([9 9 10],2),'-','Color',[.3 .3 .3],'LineWidth',.9);
 end
 plot(P(9:11,1),P(9:11,2),'k:','LineWidth',.8);plot(v(1),v(2),'ks','MarkerFaceColor','k','MarkerSize',6);
 xu=inf_.upperCrossing.point;xl=inf_.lowerCrossing.point;plot([xu(1) xl(1)],[xu(2) xl(2)],'o','Color',[.8 0 0],'MarkerSize',6,'LineWidth',1.3);
 xlim(v(1)+[-L L]);ylim(v(2)+[-L L]*.8);xlabel('x, мм');ylabel('y, мм');
 if z==1,title('H: дуга r_1 = 16 мм і береги тріщини (±w)');
 else,title({'збільшення',sprintf('перетин за %.4f мм від вершини (H_{min} = 0.12 мм)',inf_.crossingToPolylineVertex_mm)});end
end
legend({'дуга оболонки r_1 = 16 мм','верхній берег (+w)','нижній берег (−w)','осьова лінія','вершина ламаної s = 57.4 мм','перетини берегів'},'NumColumns',3,'FontSize',7,'Position',[0.1 0.005 0.8 0.09]);
exportgraphics(f,fullfile(fo,'LP2B2_crossing_vertex_ua.pdf'),'ContentType','vector');exportgraphics(f,fullfile(fo,'LP2B2_crossing_vertex_ua.png'),'Resolution',200);close(f)
% ---------------------------------------------------------------- 3 analytic sweep of r1
f=figure('Units','centimeters','Position',[2 2 16 10.5],'Color','w');hold on;grid on;box on
for k=1:4
 S=DI.sweep.(cases{k});r=[S.r1_mm];d=arrayfun(@(s)s.vertexDistance_mm,S);
 plot(r,d,'-o','Color',col(k,:),'MarkerSize',3,'MarkerFaceColor','w','LineWidth',1.1);
end
yline(.12,'r--','H_{min} = 0.12 мм','LabelHorizontalAlignment','left');
xline(15,':','r_1 = 15 (старе коло)','LabelVerticalAlignment','top');xline(16,'-','r_1 = 16 (b = 1 мм)','Color',[.8 0 0],'LabelVerticalAlignment','top');xline(18,':','r_1 = 18','LabelVerticalAlignment','bottom');
xlabel('радіус дуги оболонки навколо вершини r_1, мм');ylabel('відстань перетину берега до вершини ламаної, мм');
legend(lab,'Location','northoutside','NumColumns',4,'FontSize',8);ylim([0 2.6]);
title({'Аналітична залежність: період 4 мм (приріст тріщини)','нулі біля r_1 = 16 і 20 мм'});
exportgraphics(f,fullfile(fo,'LP2B2_radius_sweep_ua.pdf'),'ContentType','vector');exportgraphics(f,fullfile(fo,'LP2B2_radius_sweep_ua.png'),'Resolution',200);close(f)
fprintf('FIGURES done\n');
function P=rdf(O,IX,name)
k=find(strcmp({IX.file},[name '.f64']));fid=fopen(fullfile(O,'wp0_freeze_v1','raw',IX(k).file),'r','l');x=fread(fid,inf,'float64');fclose(fid);P=reshape(x,IX(k).shape(:).');
end
function B=boundary(E)
cm=E.components;B=[];
for k=1:numel(cm)
 q=cm(k);
 if strcmp(q.type,'arc'),a=linspace(q.theta0,q.theta1,300).';B=[B;q.centre(:).'+q.radius*[cos(a),sin(a)]]; %#ok<AGROW>
 else,B=[B;q.P0(:).';q.P1(:).'];end %#ok<AGROW>
end
end
