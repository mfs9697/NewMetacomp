% LP2-B2.1-WP2-R5A Ukrainian figures (read-only on EXISTING exports and the R5A JSON records; no CAD, NO generateMesh, NO FEM).
% A hole geometry and history (canonical 152-gon vs the E3 156-gon; counts of all 24 audited holes; chords by angle)
% B v2d design (prescribed hole sub-arcs and their midpoints; sub-arc length vs Hedge; near-hole quality margins; control counts)
% C boundary-discretization contract map (classes A / B / C)
ex='<repo>';S='<scratch>\lp2b2\r5a';fo=fullfile(S,'figures');
restoredefaultpath;
try
 assert(~isfolder(fo),'FIG:Exists','Figure folder exists.');mkdir(fo);set(groot,'defaultAxesFontName','Arial','defaultTextFontName','Arial','defaultAxesFontSize',8);
 ev=fullfile(ex,'docs','research','G2_LP2B2_1_evidence','r5a');AU=jsondecode(fileread(fullfile(ev,'BOUNDARY_AUDIT.json')));
 CT=jsondecode(fileread(fullfile(ex,'matlab','g2','lp2b2v2d','G2_LP2B2_1_BOUNDARY_CONTRACT.json')));RD=jsondecode(fileread(fullfile(ex,'matlab','g2','lp2b2v2d','G2_LP2B2_1_V2D_E4_READINESS.json')));
 o2=fullfile(ex,'outputs','g2_lp2b2_1_v2');D2=ldx(fullfile(o2,'experiment_v2c','E2','export'));D3=ldx(fullfile(o2,'experiment_v2c_e3','E3','export'));
 cen=[152.4 69.85;152.4 120.65;152.4 171.45];r=6.35;Rr=19.05;th=linspace(0,2*pi,2000);c=cen(1,:);
 hv=@(D)D.X3(abs(vecnorm(D.X3-c,2,2)-r)<=1e-9,:);ang=@(Q)mod(atan2(Q(:,2)-c(2),Q(:,1)-c(1))*180/pi,360);
 V2=sortrows([ang(hv(D2)),hv(D2)]);V3=sortrows([ang(hv(D3)),hv(D3)]);
 % ---------------- A
 f=figure('Units','centimeters','Position',[1 1 18 16],'Color','w');
 subplot(2,2,1);hold on;axis equal;box on;s=V2(:,1)<=30;s3=V3(:,1)<=30;
 plot(c(1)+r*cos(th),c(2)+r*sin(th),'-','Color',[.6 .6 .6]);
 plot(V2(s,2),V2(s,3),'o-','Color',[0 .45 .75],'MarkerSize',4,'MarkerFaceColor',[0 .45 .75]);plot(V3(s3,2),V3(s3,3),'s--','Color',[.85 .33 .1],'MarkerSize',4);
 xlim(c(1)+[4.9 6.7]);ylim(c(2)+[-.3 3.5]);xlabel('x, мм');ylabel('y, мм');
 legend({'коло R = 6,35 мм','152-кутник (S11, E2)','156-кутник (E3)'},'Location','southwest','FontSize',7);title('Отвір 1, сектор 0–30°: вершини');
 subplot(2,2,2);hold on;box on;grid on;q2=V2(V2(:,1)<90-1e-9,1);q3=V3(V3(:,1)<90-1e-9,1);
 plot(0:numel(q2)-1,q2,'o','Color',[0 .45 .75],'MarkerSize',3);plot(0:numel(q3)-1,q3,'s','Color',[.85 .33 .1],'MarkerSize',3);
 xlabel('номер вершини в чверті');ylabel('кут, °');legend({sprintf('152: %d відрізків/чверть',numel(q2)),sprintf('156: %d відрізків/чверть',numel(q3))},'Location','northwest','FontSize',7);
 title('Спільні лише точки 0°, 90°, 180°, 270°');
 subplot(2,2,3);hold on;box on;grid on;
 ch=@(V)vecnorm(V([2:end,1],2:3)-V(:,2:3),2,2);mid=@(V)mod(V(:,1)+.5*mod([V(2:end,1);V(1,1)+360]-V(:,1),360),360);
 plot(mid(V2),ch(V2),'.','Color',[0 .45 .75]);plot(mid(V3),ch(V3),'.','Color',[.85 .33 .1]);yline(0.31,'k--','Hedge_{отв} v2d = 0,31','LabelHorizontalAlignment','left');yline(.70*2*r*sin(pi/120),'k:','успадкований 0,2327','LabelHorizontalAlignment','left');
 xlim([0 360]);ylim([.22 .345]);xlabel('кут середини хорди, °');ylabel('хорда, мм');legend({'152','156'},'FontSize',7,'Location','northeast','Orientation','horizontal');title('Довжини хорд');
 subplot(2,2,4);hold on;box on;grid on;mn=fieldnames(AU.meshes);lbl=strrep(mn,'_','\_');N=zeros(numel(mn),3);
 for i=1:numel(mn),hh=AU.meshes.(mn{i}).holes;for k=1:3,N(i,k)=hh(k).vertices;end,end
 b=bar(N);b(1).FaceColor=[0 .45 .75];b(2).FaceColor=[.3 .65 .9];b(3).FaceColor=[.6 .8 .95];yline(152,'k--','152','LabelHorizontalAlignment','left');ylim([140 160]);
 set(gca,'XTick',1:numel(mn),'XTickLabel',lbl,'XTickLabelRotation',35);ylabel('вузлів на отворі');legend({'отвір 1','отвір 2','отвір 3'},'FontSize',7,'Location','northwest');
 title('24 отвори: 21 = канонічний 152-кутник, E3 = 156');
 exportgraphics(f,fullfile(fo,'LP2B2_R5A_holes_ua.png'),'Resolution',200);close(f)
 % ---------------- B
 f=figure('Units','centimeters','Position',[1 1 18 16],'Color','w');
 subplot(2,2,1);hold on;axis equal;box on;P=V2(V2(:,1)<=90+1e-9,:);
 fill([c(1)+r*cos(linspace(0,pi/2,200)),c(1)],[c(2)+r*sin(linspace(0,pi/2,200)),c(2)],[.95 .95 .95],'EdgeColor','none');
 for k=1:size(P,1)-1
  a0=P(k,1)*pi/180;a1=P(k+1,1)*pi/180;aa=linspace(a0,a1,12);plot(c(1)+r*cos(aa),c(2)+r*sin(aa),'-','LineWidth',1.6,'Color',[0 .45 .75]*(mod(k,2)==1)+[.85 .33 .1]*(mod(k,2)==0));
  am=(a0+a1)/2;plot(c(1)+r*cos(am),c(2)+r*sin(am),'k.','MarkerSize',5);
 end
 plot(P(:,2),P(:,3),'ko','MarkerSize',2.5,'MarkerFaceColor','w');text(c(1)+1.5,c(2)+1.5,'порожнина (мітка 0)','FontSize',7);text(c(1)+4.6,c(2)+5.4,'тверде тіло (кільце k)','FontSize',7);
 xlim(c(1)+[-.3 7.2]);ylim(c(2)+[-.3 7.2]);xlabel('x, мм');ylabel('y, мм');title({'v2d: 38 точних підарок у чверті,','ідентифікація за серединами'});
 subplot(2,2,2);hold on;box on;grid on;J=RD.holeHedgeJustification;
 bh=bar([1 2],[J.longestParentHoleSubArc_mm J.ringPrecedent.longestParentRingSubArc_mm/5]);bh.FaceColor=[.7 .7 .7];
 plot([.6 1.4],[.31 .31],'r-','LineWidth',1.5);plot([1.6 2.4],[1.75 1.75]/5,'r-','LineWidth',1.5);
 text(1,.31+.01,sprintf('0,31 (×%.3f)',J.ratioHedgeToLongest),'HorizontalAlignment','center','FontSize',7);text(2,1.75/5+.01,sprintf('1,75 (×%.3f)',J.ringPrecedent.ratio),'HorizontalAlignment','center','FontSize',7);
 set(gca,'XTick',[1 2],'XTickLabel',{'отвір: найдовша підарка','кільце: найдовша підарка ÷5'});ylabel('мм');ylim([0 .42]);title({'Hedge над найдовшою підаркою','(правило v2c)'});
 subplot(2,2,3);hold on;box on;grid on;rk=CT.remainingHoldRisks;if iscell(rk),nq=rk{5}.nearHole;else,nq=rk(5).nearHole;end;ks={'S11_soft1','E2','E3'};
 Mr=cellfun(@(k)nq.(k).nearHoleMaxNeighbourRatio,ks);Ma=cellfun(@(k)nq.(k).nearHoleMinAngle_deg,ks);
 yyaxis left;bar((1:3)-.18,Mr,.32,'FaceColor',[0 .45 .75]);yline(1.8,'--','1,8','Color',[0 .45 .75]);ylim([1 2]);ylabel('макс. відношення сусідів');
 yyaxis right;bar((1:3)+.18,Ma,.32,'FaceColor',[.85 .33 .1]);yline(20,'--','20°','Color',[.85 .33 .1]);ylim([0 45]);ylabel('мін. кут, °');
 set(gca,'XTick',1:3,'XTickLabel',{'S11 soft1','E2','E3'});title('Смуга 3 мм навколо отворів: запаси якості');
 subplot(2,2,4);axis off;SC=CT.controls;
 txt={'\bfПрограмні контролі (0 CAD, 0 сіток, 0 FEM)\rm',sprintf('MATLAB: поділ %d, перевірка отворів %d випадків',SC.matlab.subdivisionCases,SC.matlab.holeCheckCases),'   — усі як очікувалось', ...
  sprintf('Python H1–H5: %d випадків — усі як очікувалось',SC.python.cases),'MATLAB і Python H1–H5 збігаються в кожному випадку', ...
  'E3 (156) → H1, H2 — відмова; S11, H, E1, E2 → прохід','кільця v2d ≡ v2c (dl побітово однаковий)','','\bfE4 (не виконано)\rm','E4CAD: 0 генерацій; E4: 1 генерація', ...
  'бюджет 4/4 вичерпано → потрібне розширення до 5','після проходу E4 чотири пілоти S12 → ≥ 9'};
 text(0,1,txt,'VerticalAlignment','top','FontSize',7.5,'Interpreter','tex');
 exportgraphics(f,fullfile(fo,'LP2B2_R5A_v2d_design_ua.png'),'Resolution',200);close(f)
 % ---------------- C
 f=figure('Units','centimeters','Position',[1 1 18 13],'Color','w');
 subplot(1,2,1);hold on;axis equal;box on;cA=[.15 .15 .15];cB=[0 .45 .75];cC=[.2 .65 .25];
 plot([0 508 508 0 0],[0 0 203.2 203.2 0],'-','Color',cA,'LineWidth',2.2);
 plot(25.4,0,'^','Color',cA,'MarkerFaceColor',cA,'MarkerSize',7);plot(482.6,0,'o','Color',cA,'MarkerFaceColor','w','MarkerSize',7);quiver(254,225,0,-20,0,'Color',cA,'LineWidth',1.4,'MaxHeadSize',2);
 for k=1:3,plot(cen(k,1)+r*cos(th),cen(k,2)+r*sin(th),'-','Color',cB,'LineWidth',1.4);plot(cen(k,1)+Rr*cos(th),cen(k,2)+Rr*sin(th),'-','Color',cB,'LineWidth',1.4);end
 plot(D3.P(:,1),D3.P(:,2),'-','Color',cB,'LineWidth',1.6);tp=D3.P(end,:);plot(tp(1)+3.3*cos(th),tp(2)+3.3*sin(th),'-','Color',cB);
 xlim([-10 520]);ylim([-15 235]);xlabel('x, мм');ylabel('y, мм');title('Межі моделі (масштаб)');
 h1=plot(nan,nan,'-','Color',cA,'LineWidth',2);h2=plot(nan,nan,'-','Color',cB,'LineWidth',2);legend([h1 h2],{'A: фізична геометрія, ГУ','B: контрольована дискретизація'},'Location','southoutside','FontSize',7);
 subplot(1,2,2);axis off;rows=CT.contract;if ~iscell(rows),rows=num2cell(rows);end;
 L={'\bfКонтракт дискретизації меж\rm'};
 for i=1:numel(rows),cl=rows{i}.class;col='0,0,0';if strcmp(cl,'B'),col='0,0.45,0.75';elseif strcmp(cl,'C'),col='0.2,0.6,0.25';end
  L{end+1}=sprintf('\\color[rgb]{%s}%s\\color{black}  %s',col,cl,ua(rows{i}.feature)); %#ok<AGROW>
 end
 L=[L,{'','\bfРизики HOLD\rm','• кількість вузлів отвору (E3: 152→156) — v2d+H1–H5','• розбиття підарки попри Hedge 0,31 — гіпотеза, E4','• ідентифікація 456 ребер — перевірка E4CAD','• C: краї пластини, дуги оболонки, внутрішня сітка —','   лише перевірки якості, без вимог рівності'}];
 text(0,1,L,'VerticalAlignment','top','FontSize',7,'Interpreter','tex');
 exportgraphics(f,fullfile(fo,'LP2B2_R5A_contract_ua.png'),'Resolution',200);close(f)
 fprintf('FIG_DONE %s\n',strjoin({dir(fullfile(fo,'*.png')).name},', '));
catch ME
 fprintf(2,'FIG_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function s=ua(t)
m={'plate outer edges (geometry)','зовнішні краї пластини (геометрія)';'pin, roller, point load','шарнір, каток, зосереджена сила';'plate edge discretization','дискретизація країв пластини';
   'hole circles (geometry, traction-free)','кола отворів (вільні від навантаження)';'hole boundary discretization (152-gon)','дискретизація отворів (152-кутник)';
   'material interfaces (ring circles R = 19.05 mm)','межі матеріалів (кола кілець 19,05 мм)';'interface discretization (76-gon)','дискретизація інтерфейсу (76-кутник)';
   'crack banks: paired seeds','береги тріщини: парні затравки';'protected-block rim (65 nodes, 3.3 mm)','обід захищеного блока (65 вузлів, 3,3 мм)';
   'protected near-tip block and integration domains','захищений блок і області інтегрування';'envelope boundary shape and tangent points','форма оболонки і точки дотику';
   'envelope arc discretization','дискретизація дуг оболонки';'exterior interior mesh and gradation','внутрішня зовнішня сітка і градація'};
i=find(strcmp(m(:,1),t));if isempty(i),s=t;else,s=m{i,2};end
end
function D=ldx(d)
ix=jsondecode(fileread(fullfile(d,'RAW_INDEX.json')));rd=@(n)rdf(d,ix,n);D=struct('X3',rd('X3'),'T3',rd('T3'),'P',rd('crackPolyline'),'owner',rd('owner'));
end
function x=rdf(d,ix,n)
k=find(strcmp({ix.file},[n '.f64']));fid=fopen(fullfile(d,ix(k).file),'r','l');x=fread(fid,inf,'float64');fclose(fid);x=reshape(x,ix(k).shape(:).');
end
