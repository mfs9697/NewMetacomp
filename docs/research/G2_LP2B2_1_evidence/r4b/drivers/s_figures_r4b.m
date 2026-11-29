% LP2-B2.1-WP2-R4B Ukrainian figures of E3 versus E2 (read-only on EXISTING exports and the analysis JSON; no CAD, NO generateMesh, NO FEM).
% A edge-neighbour ratio maps, distributions and region maxima; B hole and ring boundary discretization (the failed audit R: 156 hole nodes) and
% interface coordinate errors; C E3 ownership, protected block and integration domains.
ex='<repo>';S='<scratch>\lp2b2\r4b';fo=fullfile(S,'figures');
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));
try
 assert(~isfolder(fo),'FIG:Exists','Figure folder exists.');mkdir(fo);set(groot,'defaultAxesFontName','Arial','defaultTextFontName','Arial','defaultAxesFontSize',8);
 G=jsondecode(fileread(fullfile(S,'E3_ANALYSIS.json')));o2=fullfile(ex,'outputs','g2_lp2b2_1_v2');
 D2=ldx(fullfile(o2,'experiment_v2c','E2','export'));D3=ldx(fullfile(o2,'experiment_v2c_e3','E3','export'));Z={D2,D3};lab={'E2 (Hgrad 1,12)','E3 (Hgrad 1,10)'};
 cen=[152.4 69.85;152.4 120.65;152.4 171.45];th=linspace(0,2*pi,1000);
 % ---------------- A
 f=figure('Units','centimeters','Position',[1 1 18 16],'Color','w');
 for k=1:2
  subplot(2,2,k);hold on;axis equal;box on;D=Z{k};[r,mid]=pairs(D.X3,D.T3);triplot(D.T3,D.X3(:,1),D.X3(:,2),'Color',[.85 .85 .85],'LineWidth',.1);plot(D.P(:,1),D.P(:,2),'k-','LineWidth',1.2);
  for dd=[6 10],Q=offc(D.P,dd);plot(Q(:,1),Q(:,2),'--','Color',[.5 .2 .6]);Q=offc(D.P,-dd);plot(Q(:,1),Q(:,2),'--','Color',[.5 .2 .6]);end
  s=r>1.4;scatter(mid(s,1),mid(s,2),14,r(s),'filled');[~,j]=max(r);plot(mid(j,1),mid(j,2),'mo','MarkerSize',12,'LineWidth',1.6);caxis([1.4 1.9]);colormap(parula);
  xlim([70 135]);ylim([0 80]);xlabel('x, мм');ylabel('y, мм');title(sprintf('%s: макс. %.3f',lab{k},max(r)));Rk{k}=r; %#ok<SAGROW>
 end
 subplot(2,2,3);hold on;box on;grid on;e=1:.025:1.9;histogram(Rk{1},e,'FaceColor',[.85 .3 .1],'FaceAlpha',.5);histogram(Rk{2},e,'FaceColor',[0 .45 .75],'FaceAlpha',.5);
 set(gca,'YScale','log');xline(1.8,'k--','1,8');xlabel('відношення сусідів через спільне ребро');ylabel('кількість пар');legend({sprintf('E2 (макс. %.3f)',max(Rk{1})),sprintf('E3 (макс. %.3f)',max(Rk{2}))},'FontSize',7);title('Розподіл (без блока)');
 subplot(2,2,4);hold on;box on;grid on;rg={'nearTip','ringZone','wake_4_6mm','wake_6_8mm','wake_8_10mm','wake_10_15mm','farExterior'};rl={'вершина','кільця','4–6','6–8','8–10','10–15','далека'};
 M=zeros(numel(rg),2);for j=1:numel(rg),M(j,1)=G.E2.regions.(rg{j}).max;M(j,2)=G.E3.regions.(rg{j}).max;end
 bar(M);set(gca,'XTick',1:numel(rg),'XTickLabel',rl);yline(1.8,'k--','1,8');ylim([1.3 1.9]);legend({'E2','E3'},'FontSize',7,'Location','northwest');title('Максимум за зонами (слід: відстань до ламаної, мм)');
 exportgraphics(f,fullfile(fo,'LP2B2_R4B_quality_ua.png'),'Resolution',200);close(f)
 % ---------------- B
 f=figure('Units','centimeters','Position',[1 1 18 15],'Color','w');
 for k=1:2
  subplot(2,2,k);hold on;axis equal;box on;D=Z{k};triplot(D.T3,D.X3(:,1),D.X3(:,2),'Color',[.6 .6 .6],'LineWidth',.2);
  v=abs(vecnorm(D.X3-cen(1,:),2,2)-6.35)<=1e-9;plot(cen(1,1)+6.35*cos(th),cen(1,2)+6.35*sin(th),'k-');plot(D.X3(v,1),D.X3(v,2),'r.','MarkerSize',8);
  xlim(cen(1,1)+[-8 8]);ylim(cen(1,2)+[-8 8]);xlabel('x, мм');ylabel('y, мм');title(sprintf('%s: отвір 1, %d вузлів',lab{k},nnz(v)));
 end
 subplot(2,2,3);hold on;box on;grid on;cl={[.85 .3 .1],[0 .45 .75]};
 for k=1:2,D=Z{k};v=abs(vecnorm(D.X3-cen(1,:),2,2)-6.35)<=1e-9;a=sort(mod(atan2(D.X3(v,2)-cen(1,2),D.X3(v,1)-cen(1,1))*180/pi,360));stairs(a,diff([a;a(1)+360]),'-','Color',cl{k},'LineWidth',1.2);end
 xline([90 180 270],':');xlim([0 360]);xlabel('кут на колі отвору 1, град');ylabel('кутовий крок, град');legend({'E2: 4 × 38 = 152','E3: 4 × 39 = 156'},'FontSize',7);title('Дискретизація отвору (аудит R вимагає 152)');
 subplot(2,2,4);hold on;box on;grid on;V=jsondecode(fileread(fullfile(S,'VERIFY_E3.json')));md=V.info.maxComponentDiff_mm;
 bar(categorical({'кільце 1','кільце 2','кільце 3'}),max(md,1e-16));set(gca,'YScale','log');yline(1e-12,'k--','10^{-12} мм');ylim([1e-16 1e-10]);ylabel('макс. компонентна похибка, мм');
 title('E3: інтерфейс 76/76/76, похибка координат (не побітово)');
 exportgraphics(f,fullfile(fo,'LP2B2_R4B_boundaries_ua.png'),'Resolution',200);close(f)
 % ---------------- C
 A3=jsondecode(fileread(fullfile(S,'AUDIT_E3.json')));
 f=figure('Units','centimeters','Position',[1 1 18 8.5],'Color','w');D=D3;
 subplot(1,3,1);hold on;axis equal;box on;own=D.owner;cm=[.85 .85 .85;.95 .6 .2;.4 .7 .3;.3 .5 .9];
 patch('Faces',D.T3,'Vertices',D.X3,'FaceVertexCData',cm(own+1,:),'FaceColor','flat','EdgeColor',[.5 .5 .5],'LineWidth',.1);plot(cen(1,1)+19.05*cos(th),cen(1,2)+19.05*sin(th),'k-');
 xlim([125 180]);ylim([42 98]);xlabel('x, мм');ylabel('y, мм');title({'E3: власники',sprintf('площі кілець %.4f мм^2',A3.info.phase.ownerAreas_mm2(1))});
 subplot(1,3,2);hold on;axis equal;box on;tip=D.P(end,:);patch('Faces',D.T3(1:2916,:),'Vertices',D.X3,'FaceColor',[1 .9 .7],'EdgeColor',[.6 .5 .3],'LineWidth',.1);
 patch('Faces',D.T3(2917:end,:),'Vertices',D.X3,'FaceColor','none','EdgeColor',[.75 .75 .75],'LineWidth',.1);for b=[1 1.6 2.4 2.6],plot(tip(1)+b*cos(th),tip(2)+b*sin(th),'-');end
 plot(tip(1)+3.3*cos(th),tip(2)+3.3*sin(th),'k-','LineWidth',1.2);plot(D.P(:,1),D.P(:,2),'k-','LineWidth',1.2);xlim(tip(1)+[-4.5 4.5]);ylim(tip(2)+[-4.5 4.5]);xlabel('x, мм');ylabel('y, мм');
 title({'E3: блок (локальна різниця 0)','області інтегрування 1111/1885/2530/2659'});
 subplot(1,3,3);axis off;q=A3.info.quality;
 text(0,.9,{'E3 проти E2 і прогнозу R4A',sprintf('T3: %d (прогноз 33 529; E2 29 806)',q.T3),sprintf('оцінка DOF: %d (прогноз 136 463)',q.estimatedDOF),sprintf('мін. кут: %.2f°',q.minAngle_deg), ...
  sprintf('макс. відношення: %.3f (E2 1,870)',q.maxNeighborRatio),'смуга 6–8 мм: 1,870 → 1,482','отвори: 152 → 156 вузлів','аудит: не пройдено лише R'},'VerticalAlignment','top','FontSize',8);
 exportgraphics(f,fullfile(fo,'LP2B2_R4B_owner_block_summary_ua.png'),'Resolution',200);close(f)
 fprintf('FIGURES_R4B done\n');
catch ME
 fprintf(2,'FIGURES_R4B_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function D=ldx(d)
ix=jsondecode(fileread(fullfile(d,'RAW_INDEX.json')));rd=@(n)rdf(d,ix,n);D=struct('X3',rd('X3'),'T3',rd('T3'),'P',rd('crackPolyline'),'owner',rd('owner'));
end
function x=rdf(d,ix,n)
k=find(strcmp({ix.file},[n '.f64']));fid=fopen(fullfile(d,ix(k).file),'r','l');x=fread(fid,inf,'float64');fclose(fid);x=reshape(x,ix(k).shape(:).');
end
function [r,mid]=pairs(X,T)
h=max([vecnorm(X(T(:,2),:)-X(T(:,1),:),2,2),vecnorm(X(T(:,3),:)-X(T(:,2),:),2,2),vecnorm(X(T(:,1),:)-X(T(:,3),:),2,2)],[],2);
E=sort([T(:,[1 2]);T(:,[2 3]);T(:,[3 1])],2);el=repmat((1:size(T,1)).',3,1);[~,~,ic]=unique(E,'rows');[s,o]=sort(ic);d=find(s(2:end)==s(1:end-1));a=el(o(d));b=el(o(d+1));
k=~(a<=2916&b<=2916);a=a(k);b=b(k);dd=d(k);r=max(h(a)./h(b),h(b)./h(a));Ee=E(o(dd),:);mid=.5*(X(Ee(:,1),:)+X(Ee(:,2),:));
end
function Q=offc(P,d)
t=diff(P);t=t./vecnorm(t,2,2);n=[-t(:,2),t(:,1)];Q=[];for k=1:size(t,1),Q=[Q;P(k,:)+d*n(k,:);P(k+1,:)+d*n(k,:)];end %#ok<AGROW>
end
