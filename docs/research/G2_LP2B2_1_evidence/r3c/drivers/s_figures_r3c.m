% LP2-B2.1-WP2-R3C Ukrainian diagnostic figures of E1 / E2 (read-only on the EXISTING arm arrays, the parent STATE and the phase map; no CAD,
% NO generateMesh, NO FEM). A interface vertices by quadrant and coordinate errors; B local / global mesh quality (neighbour ratio) with the
% worst pair; C the 1 mm ring-envelope region, material ownership, protected near-tip block and integration domains.
ex='<repo>';o2=fullfile(ex,'outputs','g2_lp2b2_1_v2','experiment_v2c');
fo='<scratch>\lp2b2\r3c\figures';
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));
try
 assert(~isfolder(fo),'FIG:Exists','Figure folder exists.');mkdir(fo);
 C=g2_lp2b1s11_context('Preflight',false);pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;cen=g.centres_mm;c1=cen(1,:);R=19.05;
 St=g2_trajectory_record('read',fullfile(ex,'outputs','g2_lp2b1_s11_v1','run_lp2b1_s11_v1','soft1','S11','STATE.mat'));Pp=St.clearanceGeometry.ringPolygons{1};
 E1=load(fullfile(o2,'E1','ARM_ARRAYS.mat'));E2=load(fullfile(o2,'E2','ARM_ARRAYS.mat'));A2=jsondecode(fileread(fullfile(o2,'E2','ARM.json')));
 P=E2.crackPolyline;tip=P(end,:);d=norm(c1-tip);u=(c1-tip)/d;up=[-u(2),u(1)];sa=(20.05-15)/d;ca=sqrt(1-sa^2);np=-sa*u+ca*up;nm=-sa*u-ca*up;phi=atan2(u(2),u(1));thE=pi/2+asin(sa);aa=linspace(phi-thE,phi+thE,400).';bb=linspace(phi+thE,phi+2*pi-thE,400).';EB=[c1+20.05*[cos(aa),sin(aa)];tip+15*np;tip+15*[cos(bb(2:end-1)),sin(bb(2:end-1))];tip+15*nm;c1+20.05*[cos(aa(1)),sin(aa(1))]];
 set(groot,'defaultAxesFontName','Arial','defaultTextFontName','Arial','defaultAxesFontSize',9);th=linspace(0,2*pi,1500);circ=@(c,r,s,varargin)plot(c(1)+r*cos(th),c(2)+r*sin(th),s,varargin{:});
 ring=@(D)D.X3(abs(vecnorm(D.X3-c1,2,2)-R)<=1e-9,:);ang=@(Q)mod(atan2(Q(:,2)-c1(2),Q(:,1)-c1(1))*180/pi,360);
 % ---------------- A: interface vertices, quadrants, coordinate errors
 f=figure('Units','centimeters','Position',[2 2 18 16],'Color','w');
 Q1=ring(E1);Q2=ring(E2);
 for z=1:2
  subplot(2,2,z);hold on;axis equal;box on;D={E1,E2};D=D{z};triplot(D.T3,D.X3(:,1),D.X3(:,2),'Color',[.7 .7 .7],'LineWidth',.2);
  circ(c1,R,'-','Color',[.1 .45 .1],'LineWidth',.8);plot(EB(:,1),EB(:,2),'-','Color',[0 .3 .8],'LineWidth',1.3);Qz={Q1,Q2};Qz=Qz{z};
  dn=arrayfun(@(i)min(vecnorm(Pp-Qz(i,:),2,2)),1:size(Qz,1));
  plot(Pp(:,1),Pp(:,2),'ko','MarkerSize',5);plot(Qz(dn<=1e-12,1),Qz(dn<=1e-12,2),'.','Color',[.1 .45 .1],'MarkerSize',10);plot(Qz(dn>1e-12,1),Qz(dn>1e-12,2),'.','Color',[.85 0 0],'MarkerSize',12);
  xlim([150 175]);ylim([48 92]);xlabel('x, мм');ylabel('y, мм');tt={'E1 (рушій v2): кільце 1, 78 вузлів','E2 (рушій v2c): кільце 1, 76 вузлів'};title(tt{z});
 end
 subplot(2,2,3);hold on;box on;grid on
 a1=sort(ang(Q1));a2=sort(ang(Q2));ap=sort(ang(Pp));stairs(a1,diff([a1;a1(1)+360]),'-','Color',[.85 0 0],'LineWidth',1.1);stairs(a2,diff([a2;a2(1)+360]),'-','Color',[0 .3 .8],'LineWidth',1.6);
 stairs(ap,diff([ap;ap(1)+360]),'k--','LineWidth',.9);xline([90 180 270],':');xlim([0 360]);xlabel('кут на колі кільця 1, град');ylabel('кутовий крок, град');
 legend({'E1 (20/19/19/20 відрізків)','E2 (19/19/19/19)','батьківський 76-кутник'},'Location','southoutside','FontSize',7);title('Розбиття за чвертями');
 subplot(2,2,4);hold on;box on;grid on
 e2=arrayfun(@(i)min(max(abs(Pp-Q2(i,:)),[],2)),1:size(Q2,1));e1=arrayfun(@(i)min(max(abs(Pp-Q1(i,:)),[],2)),1:size(Q1,1));
 semilogy(ang(Q1),max(e1,1e-16),'o','Color',[.85 0 0],'MarkerSize',4);semilogy(ang(Q2),max(e2,1e-16),'.','Color',[0 .3 .8],'MarkerSize',10);yline(1e-12,'k--','10^{-12} мм');
 set(gca,'YScale','log');ylim([1e-16 10]);xlim([0 360]);xlabel('кут, град');ylabel('макс. компонентна похибка, мм');title('Похибка координат інтерфейсу (0 показано як 10^{-16})');
 legend({'E1','E2'},'Location','southoutside','FontSize',7);
 exportgraphics(f,fullfile(fo,'LP2B2_R3C_interface_ua.png'),'Resolution',220);close(f)
 % ---------------- B: neighbour ratio (global / local) and the worst pair
 f=figure('Units','centimeters','Position',[2 2 18 15],'Color','w');
 [r1,m1,~]=nratio(E1);[r2,m2,w2]=nratio(E2);
 subplot(2,2,[1 2]);hold on;axis equal;box on;patch('Faces',E2.T3,'Vertices',E2.X3,'FaceVertexCData',m2,'FaceColor','flat','EdgeColor','none');colormap(parula);caxis([1 1.9]);cb=colorbar;cb.Label.String='макс. відношення до сусідів';
 for h=1:3,circ(cen(h,:),R,'-','Color','w','LineWidth',.6);end;plot(EB(:,1),EB(:,2),'-','Color','r','LineWidth',1);plot(P(:,1),P(:,2),'k-','LineWidth',1);
 plot(w2(1),w2(2),'mo','MarkerSize',14,'LineWidth',2);xlim([0 260]);ylim([0 203.2]);xlabel('x, мм');ylabel('y, мм');
 title(sprintf('E2: відношення розмірів сусідніх елементів; максимум %.4f (> 1,8) у вільній зовнішній зоні',max(r2)));
 subplot(2,2,3);hold on;axis equal;box on;patch('Faces',E2.T3,'Vertices',E2.X3,'FaceVertexCData',m2,'FaceColor','flat','EdgeColor',[.3 .3 .3],'LineWidth',.2);caxis([1 1.9]);
 plot(P(:,1),P(:,2),'k-','LineWidth',1.2);plot(w2(1),w2(2),'mo','MarkerSize',14,'LineWidth',2);xlim(w2(1)+[-8 8]);ylim(w2(2)+[-8 8]);xlabel('x, мм');ylabel('y, мм');title('Найгірша пара E2 (52,5 мм від кільця 1)');
 subplot(2,2,4);hold on;box on;grid on;edges=1:.025:1.9;histogram(r1,edges,'FaceColor',[.85 0 0],'FaceAlpha',.5);histogram(r2,edges,'FaceColor',[0 .3 .8],'FaceAlpha',.5);
 xline(1.8,'k--','1,8');set(gca,'YScale','log');xlabel('відношення розмірів сусідніх елементів');ylabel('кількість пар');legend({sprintf('E1 (макс. %.3f)',max(r1)),sprintf('E2 (макс. %.3f)',max(r2))},'FontSize',7);title('Розподіл відношень');
 exportgraphics(f,fullfile(fo,'LP2B2_R3C_quality_ua.png'),'Resolution',220);close(f)
 % ---------------- C: 1 mm region, ownership, near-tip block and integration domains (E2)
 [~,PM]=evalc('g2_material_phase_map(E2.X6,E2.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
 f=figure('Units','centimeters','Position',[2 2 18 8.5],'Color','w');
 subplot(1,3,1);hold on;axis equal;box on;triplot(E2.T3,E2.X3(:,1),E2.X3(:,2),'Color',[.4 .4 .4],'LineWidth',.25);circ(c1,R,'-','Color',[.1 .45 .1],'LineWidth',1.2);plot(EB(:,1),EB(:,2),'-','Color',[0 .3 .8],'LineWidth',1.4);
 xlim([168 174]);ylim([64 76]);xlabel('x, мм');ylabel('y, мм');title({'Шар 1 мм','кільце–оболонка (E2)'});
 subplot(1,3,2);hold on;axis equal;box on;own=PM.annulusOf;cm=[.85 .85 .85;.95 .6 .2;.4 .7 .3;.3 .5 .9];
 patch('Faces',E2.T3,'Vertices',E2.X3,'FaceVertexCData',cm(own+1,:),'FaceColor','flat','EdgeColor',[.5 .5 .5],'LineWidth',.1);circ(c1,R,'k-','LineWidth',.8);
 xlim([125 180]);ylim([42 98]);xlabel('x, мм');ylabel('y, мм');title({'Власники (E2)',sprintf('матриця %d, кільце 1 %d T3',nnz(own==0),nnz(own==1))});
 subplot(1,3,3);hold on;axis equal;box on;blk=1:2916;
 patch('Faces',E2.T3(blk,:),'Vertices',E2.X3,'FaceColor',[1 .9 .7],'EdgeColor',[.6 .5 .3],'LineWidth',.1);patch('Faces',E2.T3(2917:end,:),'Vertices',E2.X3,'FaceColor','none','EdgeColor',[.75 .75 .75],'LineWidth',.1);
 for b=[1.0 1.6 2.4 2.6],circ(tip,b,'-','LineWidth',.9);end;circ(tip,3.3,'k-','LineWidth',1.2);plot(P(:,1),P(:,2),'k-','LineWidth',1.2);xlim(tip(1)+[-4.5 4.5]);ylim(tip(2)+[-4.5 4.5]);
 xlabel('x, мм');ylabel('y, мм');title({'Захищений блок','і області інтегрування'});
 exportgraphics(f,fullfile(fo,'LP2B2_R3C_gap_owner_block_ua.png'),'Resolution',220);close(f)
 fprintf('FIGURES_R3C done E1max=%.4f E2max=%.4f worst=(%.3f, %.3f) ring1 E1=%d E2=%d\n',max(r1),max(r2),w2(1),w2(2),size(Q1,1),size(Q2,1));
catch ME
 fprintf(2,'FIGURES_R3C_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function [r,m,w]=nratio(D)
X=D.X3;T=D.T3;L=max([vecnorm(X(T(:,2),:)-X(T(:,1),:),2,2),vecnorm(X(T(:,3),:)-X(T(:,2),:),2,2),vecnorm(X(T(:,1),:)-X(T(:,3),:),2,2)],[],2);
E=sort([T(:,[1 2]);T(:,[2 3]);T(:,[3 1])],2);el=repmat((1:size(T,1)).',3,1);[~,~,ic]=unique(E,'rows');[s,o]=sort(ic);d=find(s(2:end)==s(1:end-1));a=el(o(d));b=el(o(d+1));
r=max(L(a)./L(b),L(b)./L(a));m=ones(size(T,1),1);m=max(m,accumarray(a,r,[size(T,1),1],@max));m=max(m,accumarray(b,r,[size(T,1),1],@max));
[~,k]=max(r);w=mean([mean(X(T(a(k),:),:),1);mean(X(T(b(k),:),:),1)],1);
end
