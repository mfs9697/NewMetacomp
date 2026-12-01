% LP2-B2.1-WP2-R2 Ukrainian diagnostic figures of the H pilot mesh (read-only on the EXISTING pilot_v2b/H arrays and the accepted soft1 S11
% mesh; no CAD, NO generateMesh, NO FEM). Panels: full geometry, envelope, crack tip and collar, rings, mesh transitions (longest edge),
% ring-1 interface discretization of H (78 vertices) vs the accepted S11 76-gon.
ex='<repo>';o2=fullfile(ex,'outputs','g2_lp2b2_1_v2');
fo='<scratch>\lp2b2\r2\figures';
try
 assert(~isfolder(fo),'FIG:Exists','Figure folder exists.');mkdir(fo);
 D=load(fullfile(o2,'pilot_v2b','H','ATTEMPT_ARRAYS.mat'));A=jsondecode(fileread(fullfile(o2,'pilot_v2b','H','ATTEMPT.json')));
 S=load(fullfile(ex,'outputs','g2_lp2b1_s11_v1','run_lp2b1_s11_v1','soft1','S11','MESH.mat'));
 F=jsondecode(fileread(fullfile(ex,'outputs','g2_lp2b2_1_v1','wp0_freeze_v1','S12_CANDIDATES.json')));g=F.geometry;cen=g.centres_mm;RR=g.ringR_mm;RH=g.holeR_mm;
 X=D.X3;T=D.T3;P=D.crackPolyline;tip=P(end,:);c1=cen(1,:);tp=A.design.info.tangentPoints;
 set(groot,'defaultAxesFontName','Arial','defaultTextFontName','Arial','defaultAxesFontSize',9);th=linspace(0,2*pi,1500);
 L=[vecnorm(X(T(:,2),:)-X(T(:,1),:),2,2),vecnorm(X(T(:,3),:)-X(T(:,2),:),2,2),vecnorm(X(T(:,1),:)-X(T(:,3),:),2,2)];hm=max(L,[],2);
 % analytic envelope boundary conv(D(T,15) U D(c1,20.05))
 d=norm(c1-tip);u=(c1-tip)/d;phi=atan2(u(2),u(1));al=asin((20.05-15)/d);thE=pi/2+al;
 a1=linspace(phi-thE,phi+thE,400);a2=linspace(phi+thE,phi+2*pi-thE,400);
 EB=[c1+20.05*[cos(a1).',sin(a1).'];tp.Aplus.';tip+15*[cos(a2(2:end-1)).',sin(a2(2:end-1)).'];tp.Aminus.';tp.Bminus.'];
 circ=@(c,r,s,varargin)plot(c(1)+r*cos(th),c(2)+r*sin(th),s,varargin{:});
 % ------------------------------------------------ figure 1: full geometry and envelope region
 f=figure('Units','centimeters','Position',[2 2 18 19],'Color','w');
 subplot(2,1,1);hold on;axis equal;box on
 triplot(T,X(:,1),X(:,2),'Color',[.55 .55 .55],'LineWidth',.15);
 for h=1:3,circ(cen(h,:),RR,'-','Color',[.1 .45 .1],'LineWidth',.8);circ(cen(h,:),RH,'-','Color','k','LineWidth',.8);end
 plot(EB(:,1),EB(:,2),'-','Color',[0 .3 .8],'LineWidth',1.2);plot(P(:,1),P(:,2),'r-','LineWidth',1.2);
 title(sprintf('H, S12: уся пластина, %d T3, %d вузлів T6 (одна генерація сітки)',size(T,1),A.T6nodes));xlabel('x, мм');ylabel('y, мм');
 subplot(2,1,2);hold on;axis equal;box on
 triplot(T,X(:,1),X(:,2),'Color',[.5 .5 .5],'LineWidth',.2);
 circ(c1,RR,'-','Color',[.1 .45 .1],'LineWidth',1.3);circ(c1,RH,'-','Color','k','LineWidth',1);
 circ(tip,15,'--','Color',[.6 .1 .1],'LineWidth',1);circ(tip,3.3,'-','Color',[.8 .4 0],'LineWidth',1.2);
 plot(EB(:,1),EB(:,2),'-','Color',[0 .3 .8],'LineWidth',1.6);plot(P(:,1),P(:,2),'r-','LineWidth',1.4);
 q=[tp.Aplus.';tp.Bplus.';tp.Bminus.';tp.Aminus.'];plot(q(:,1),q(:,2),'s','Color',[0 .3 .8],'MarkerFaceColor',[0 .3 .8],'MarkerSize',4);
 xlim([98 176]);ylim([45 95]);xlabel('x, мм');ylabel('y, мм');
 title('Оболонка згущення conv(D(T,15) \cup D(c_1,20.05)), кільце 1, комір 3,3 мм');
 legend({'сітка T3','кільце 1 (R = 19,05 мм)','отвір 1','старе напрямне коло 15 мм','комір 3,3 мм','межа оболонки','траєкторія S0–S12','точки дотику'},'NumColumns',4,'FontSize',7,'Units','normalized','Position',[0.06 0.005 0.88 0.05]);
 exportgraphics(f,fullfile(fo,'LP2B2_R2_H_geometry_ua.png'),'Resolution',220);exportgraphics(f,fullfile(fo,'LP2B2_R2_H_geometry_ua.pdf'),'ContentType','vector');close(f)
 % ------------------------------------------------ figure 2: tip, collar and mesh transitions (longest edge)
 f=figure('Units','centimeters','Position',[2 2 18 9],'Color','w');colormap(parula);
 lims={[tip(1)-5 tip(1)+5],[tip(2)-5 tip(2)+5];[98 176],[45 95]};ttl={'Вершина тріщини: захищений блок і комір 3,3 мм','Перехідні зони: найдовше ребро T3, мм'};
 for z=1:2
  subplot(1,2,z);hold on;axis equal;box on
  patch('Faces',T,'Vertices',X,'FaceVertexCData',hm,'FaceColor','flat','EdgeColor',[.3 .3 .3],'LineWidth',.1);
  circ(tip,3.3,'-','Color',[1 1 1],'LineWidth',1.2);circ(c1,RR,'-','Color','k','LineWidth',1);plot(EB(:,1),EB(:,2),'-','Color',[1 0 0],'LineWidth',1.2);
  plot(P(:,1),P(:,2),'k-','LineWidth',1.2);xlim(lims{z,1});ylim(lims{z,2});set(gca,'ColorScale','log');caxis([0.05 8]);cb=colorbar;cb.Label.String='найдовше ребро, мм';
  title(ttl{z});xlabel('x, мм');ylabel('y, мм');
 end
 exportgraphics(f,fullfile(fo,'LP2B2_R2_H_tip_transitions_ua.png'),'Resolution',220);close(f)
 % ------------------------------------------------ figure 3: ring-1 interface, H (78) vs accepted S11 (76)
 onH=abs(vecnorm(X-c1,2,2)-RR)<=1e-9;onS=abs(vecnorm(S.X3-c1,2,2)-RR)<=1e-9;
 aH=sort(mod(atan2(X(onH,2)-c1(2),X(onH,1)-c1(1)),2*pi));aS=sort(mod(atan2(S.X3(onS,2)-c1(2),S.X3(onS,1)-c1(1)),2*pi));
 same=arrayfun(@(a)min(abs(angle(exp(1i*(aS-a)))))<1e-9,aH);
 f=figure('Units','centimeters','Position',[2 2 18 11],'Color','w');
 subplot(1,2,1);set(gca,'Position',[0.07 0.27 0.38 0.65]);hold on;axis equal;box on
 triplot(T,X(:,1),X(:,2),'Color',[.6 .6 .6],'LineWidth',.2);circ(c1,RR,'-','Color',[.1 .45 .1],'LineWidth',.8);plot(EB(:,1),EB(:,2),'-','Color',[0 .3 .8],'LineWidth',1.4);
 pH=c1+RR*[cos(aH),sin(aH)];pS=c1+RR*[cos(aS),sin(aS)];
 plot(pS(:,1),pS(:,2),'o','Color',[0 0 0],'MarkerSize',5);plot(pH(same,1),pH(same,2),'.','Color',[.1 .45 .1],'MarkerSize',10);plot(pH(~same,1),pH(~same,2),'.','Color',[.85 0 0],'MarkerSize',12);
 xlim([150 175]);ylim([48 92]);xlabel('x, мм');ylabel('y, мм');title('Кільце 1, бік під дугою оболонки');
 legend({'сітка H','коло кільця 1','межа оболонки (1 мм від кільця)','вузли S11 (76)','вузли H = S11','вузли H, зміщені/нові'},'NumColumns',3,'FontSize',7,'Units','normalized','Position',[0.04 0.005 0.92 0.08]);
 subplot(1,2,2);set(gca,'Position',[0.57 0.27 0.40 0.65]);hold on;box on;grid on
 gH=diff([aH;aH(1)+2*pi])*180/pi;gS=diff([aS;aS(1)+2*pi])*180/pi;
 stairs(aH*180/pi,gH,'-','Color',[.85 0 0],'LineWidth',1.1);stairs(aS*180/pi,gS,'-','Color','k','LineWidth',1.1);
 xlim([0 360]);xlabel('кутова позиція на колі кільця 1, град');ylabel('кутовий крок, град');
 title(sprintf('Хорди кільця 1: H %d, S11 %d (вимога 76)',numel(aH),numel(aS)));legend({'H (S12)','S11 (прийнята)'},'Location','best','FontSize',8);
 exportgraphics(f,fullfile(fo,'LP2B2_R2_H_ring1_interface_ua.png'),'Resolution',220);close(f)
 fprintf('FIGURES_R2 done ring1 H=%d S11=%d changed=%d\n',numel(aH),numel(aS),nnz(~same));
catch ME
 fprintf(2,'FIGURES_R2_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
