% LP2-B2.1-WP2-R5B Ukrainian figures of E4 versus E3 and the accepted S11 soft1 parent (read-only on EXISTING exports and the analysis JSON;
% no CAD, NO generateMesh, NO FEM). A boundaries (holes and rings vs parent, counts, areas); B mesh quality (ratio maps, distributions, region
% maxima, near-hole band); C cost, preservation and verdict summary.
ex='<repo>';S='<scratch>\lp2b2\r5b';fo=fullfile(S,'figures');
restoredefaultpath;
try
 assert(~isfolder(fo),'FIG:Exists','Figure folder exists.');mkdir(fo);set(groot,'defaultAxesFontName','Arial','defaultTextFontName','Arial','defaultAxesFontSize',8);
 G=jsondecode(fileread(fullfile(S,'E4_ANALYSIS.json')));o2=fullfile(ex,'outputs','g2_lp2b2_1_v2');
 D3=ldx(fullfile(o2,'experiment_v2c_e3','E3','export'));D4=ldx(fullfile(o2,'experiment_v2d_e4','E4','export'));
 P1=rdf(fullfile(o2,'experiment_v2d_e4','E4','export'),jsondecode(fileread(fullfile(o2,'experiment_v2d_e4','E4','export','RAW_INDEX.json'))),'parentHole1');
 cen=[152.4 69.85;152.4 120.65;152.4 171.45];r=6.35;th=linspace(0,2*pi,2000);c=cen(1,:);cE4=[0 .45 .75];cE3=[.85 .33 .1];cS=[.4 .4 .4];
 hv=@(D,rad,k)D.X3(abs(vecnorm(D.X3-cen(k,:),2,2)-rad)<=1e-9,:);
 % ---------------- A
 f=figure('Units','centimeters','Position',[1 1 18 16],'Color','w');
 subplot(2,2,1);hold on;axis equal;box on;
 triplot(D4.T3,D4.X3(:,1),D4.X3(:,2),'Color',[.75 .75 .75],'LineWidth',.2);plot(c(1)+r*cos(th),c(2)+r*sin(th),'-','Color',[.3 .3 .3]);
 V4=hv(D4,r,1);V3=hv(D3,r,1);plot(P1(:,1),P1(:,2),'o','Color',cS,'MarkerSize',6);plot(V4(:,1),V4(:,2),'.','Color',cE4,'MarkerSize',9);plot(V3(:,1),V3(:,2),'x','Color',cE3,'MarkerSize',4);
 xlim(c(1)+[4.4 6.8]);ylim(c(2)+[-.5 3.6]);xlabel('x, мм');ylabel('y, мм');legend({'сітка E4','коло','батьківський 152-кутник','вузли E4','вузли E3 (156)'},'Location','southwest','FontSize',6.5);
 title('Отвір 1: вузли E4 = батьківські вершини');
 subplot(2,2,2);hold on;box on;grid on;N=zeros(3,6);ks={'S11_soft1','E3','E4'};
 for i=1:3,for k=1:3,N(i,k)=G.(ks{i}).polygons.hole(k).nodes;N(i,k+3)=G.(ks{i}).polygons.ring(k).nodes;end,end
 b=bar(N(:,1:3));for j=1:3,b(j).FaceColor=[.2 .5 .8]+[.25 .15 .05]*(j-1);end;yline(152,'k--','152','LabelHorizontalAlignment','left');ylim([140 160]);
 set(gca,'XTick',1:3,'XTickLabel',{'S11 soft1','E3','E4'});ylabel('вузлів на отворі');title(sprintf('Отвори: E4 %d/%d/%d; кільця %d/%d/%d',N(3,1:3),N(3,4:6)));
 subplot(2,2,3);hold on;box on;grid on;E=zeros(3,2);
 for i=1:3,E(i,1)=max([G.(ks{i}).polygons.ring.maxComponentDiffToParent_mm]);m=arrayfun(@(p)getf(p,'maxComponentDiffToParent_mm',nan),G.(ks{i}).polygons.hole);E(i,2)=max(m);end
 bb=bar(max(E,1e-16));set(gca,'YScale','log');bb(1).FaceColor=[.45 .45 .45];bb(2).FaceColor=cE4;yline(1e-12,'r--','допуск 10^{-12} мм');ylim([1e-16 1e-10]);
 set(gca,'XTick',1:3,'XTickLabel',{'S11 soft1','E3','E4'});ylabel('макс. відхилення від батька, мм');legend({'кільця','отвори'},'FontSize',7,'Location','northwest');
 text(2.15,3e-16,'E3: 156 ≠ 152','FontSize',7,'Color',cE3);title('Відхилення координат (0 показано як 10^{-16})');
 subplot(2,2,4);hold on;box on;grid on;Ar=zeros(3,2);
 for i=1:3,Ar(i,1)=G.(ks{i}).areas.ring1.ownedArea_mm2;Ar(i,2)=G.(ks{i}).areas.ring1.voidArea_mm2;end
 yyaxis left;bar((1:3)-.18,Ar(:,1)-1012.15,.32,'FaceColor',cE4);ylabel('площа кільця 1 − 1012,15, мм^2');ylim([-0.003 0.004]);
 yyaxis right;bar((1:3)+.18,Ar(:,2)-126.64,.32,'FaceColor',cE3);ylabel('площа отвору 1 − 126,64, мм^2');ylim([-0.003 0.004]);
 set(gca,'XTick',1:3,'XTickLabel',{'S11 soft1','E3','E4'});title(sprintf('Площі: E4 = S11 (кільце %.6f, отвір %.6f мм^2)',Ar(3,1),Ar(3,2)));
 exportgraphics(f,fullfile(fo,'LP2B2_R5B_boundaries_ua.png'),'Resolution',200);close(f)
 % ---------------- B
 f=figure('Units','centimeters','Position',[1 1 18 16],'Color','w');Z={D3,D4};lab={'E3 (156, Hgrad 1,10)','E4 (152, Hgrad 1,10)'};
 for k=1:2
  subplot(2,2,k);hold on;axis equal;box on;D=Z{k};[rr,mid]=pairs(D.X3,D.T3);triplot(D.T3,D.X3(:,1),D.X3(:,2),'Color',[.85 .85 .85],'LineWidth',.1);plot(D.P(:,1),D.P(:,2),'k-','LineWidth',1.2);
  s=rr>1.4;scatter(mid(s,1),mid(s,2),14,rr(s),'filled');[~,j]=max(rr);plot(mid(j,1),mid(j,2),'mo','MarkerSize',12,'LineWidth',1.6);caxis([1.4 1.8]);colormap(parula);
  for kk=1:3,plot(cen(kk,1)+r*cos(th),cen(kk,2)+r*sin(th),'k-');end
  xlim([70 175]);ylim([0 110]);xlabel('x, мм');ylabel('y, мм');title(sprintf('%s: макс. %.3f',lab{k},max(rr)));
 end
 subplot(2,2,3);hold on;box on;grid on;hk=fieldnames(G.E4.ratioHistogramExterior);x=1.025:.05:1.875;
 h3=cellfun(@(q)G.E3.ratioHistogramExterior.(q),hk);h4=cellfun(@(q)G.E4.ratioHistogramExterior.(q),hk);hs=cellfun(@(q)G.S11_soft1.ratioHistogramExterior.(q),hk);
 semilogy(x,max(hs,.5),'-o','Color',cS,'MarkerSize',3);semilogy(x,max(h3,.5),'-s','Color',cE3,'MarkerSize',3);semilogy(x,max(h4,.5),'-d','Color',cE4,'MarkerSize',3);set(gca,'YScale','log');
 xline(1.8,'k--','1,8');xlabel('відношення сусідів (без блока)');ylabel('кількість пар');legend({sprintf('S11 (%.3f)',G.S11_soft1.maxRatioExterior),sprintf('E3 (%.3f)',G.E3.maxRatioExterior),sprintf('E4 (%.3f)',G.E4.maxRatioExterior)},'FontSize',7);title('Розподіл відношень');
 subplot(2,2,4);hold on;box on;grid on;rg={'nearTip','ringZone','wake_4_6mm','wake_6_8mm','wake_8_10mm','wake_10_15mm','farExterior'};rl={'вершина','кільця','4–6','6–8','8–10','10–15','далека'};
 M=zeros(numel(rg),3);for j=1:numel(rg),M(j,1)=G.S11_soft1.regions.(rg{j}).max;M(j,2)=G.E3.regions.(rg{j}).max;M(j,3)=G.E4.regions.(rg{j}).max;end
 bh=bar(M);bh(1).FaceColor=cS;bh(2).FaceColor=cE3;bh(3).FaceColor=cE4;set(gca,'XTick',1:numel(rg),'XTickLabel',rl);yline(1.8,'k--','1,8');ylim([1.2 1.9]);
 legend({'S11','E3','E4'},'FontSize',7,'Location','northwest');title(sprintf('Макс. за зонами; смуга 3 мм біля отворів: E4 %.3f / %.1f°',G.E4.nearHole3mm.maxRatio,G.E4.nearHole3mm.minAngle_deg));
 exportgraphics(f,fullfile(fo,'LP2B2_R5B_quality_ua.png'),'Resolution',200);close(f)
 % ---------------- C
 f=figure('Units','centimeters','Position',[1 1 18 11],'Color','w');
 subplot(1,3,1);hold on;box on;grid on;T=[G.S11_soft1.T3 G.E3.T3 G.E4.T3];bc=bar(T/1000,'FaceColor','flat');bc.CData=[cS;cE3;cE4];yline(40,'r--','40 000');ylim([0 42]);
 set(gca,'XTick',1:3,'XTickLabel',{'S11','E3','E4'});ylabel('T3, тис.');title(sprintf('E4: %d T3, DOF %d, %.2f ГіБ',G.E4.T3,G.cost.E4.estimatedDOF,G.cost.E4.peakWorkingSet_GiB));
 subplot(1,3,2);hold on;box on;grid on;ig=fieldnames(G.preservation.integrationE4);n4=cellfun(@(q)G.preservation.integrationE4.(q){1},ig);n3=cellfun(@(q)G.preservation.integrationE3.(q){1},ig);
 bar([n3 n4]);set(gca,'XTick',1:numel(ig),'XTickLabel',strrep(ig,'_','\_'));legend({'E3','E4'},'FontSize',7,'Location','northwest');ylabel('трикутників в області');title('Області інтегрування (E4 = E3)');
 subplot(1,3,3);axis off;
 txt={'\bfE4CAD_PASS; E4: закріплений вердикт PASS\rm','\bfдоповнення (заморожене): HOLD — s\_cadBinding\rm','(ключ controls відсутній у записі E4CAD за конструкцією)','інформативне доповнення v2: PASS', ...
  'E4CAD: 14/14, незалежна перевірка 8/8','E4: 60/60 застосовних, 64 імена','I1–I5 і H1–H5: MATLAB і Python','11/11 жорстких перевірок аудиту', ...
  sprintf('відхилення ≤ %.1e мм (не побітово)',max([G.verifiers.holes.maxComponentDiff_mm(:);G.verifiers.interface.maxComponentDiff_mm(:)])),'площі кілець і отворів = S11', ...
  'блок: різниця 0; області інтегрування = E3','','генерації: 5 з 5','розв''язувач: 0'};
 text(0,1,txt,'VerticalAlignment','top','FontSize',8,'Interpreter','tex');
 exportgraphics(f,fullfile(fo,'LP2B2_R5B_summary_ua.png'),'Resolution',200);close(f)
 fprintf('FIG_DONE %s\n',strjoin({dir(fullfile(fo,'*.png')).name},', '));
catch ME
 fprintf(2,'FIG_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function v=getf(S,f,d),if isfield(S,f)&&~isempty(S.(f)),v=S.(f);else,v=d;end,end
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
