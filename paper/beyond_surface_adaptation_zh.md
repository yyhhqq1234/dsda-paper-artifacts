# 表面适配之外：面向自主二进制逆向工程与安全智能体的解耦系统领域适配与因果门控

**杨涵钦**¹，**尚平**¹\*  
(¹ 杭州电子科技大学，浙江 杭州 310018，中国)  
(第一作者：杨涵钦，电子邮箱：25010710@hdu.edu.cn；\* 通讯作者：尚平，电子邮箱：shangping@hdu.edu.cn)  

---

**中图法分类号**：TP309.2 (网络空间安全)；TP391 (人工智能与自然语言处理) &emsp; **文献标识码**：A

---

### 摘要

针对大语言模型（LLM）驱动的自主软件智能体在底层系统安全、二进制逆向工程及内核调试等任务关键型环境中面临的“领域专业能力获取”与“特权安全行为可控”之间的双重特化困境，开展系统性的实证与理论研究。实证揭示了传统监督微调中的四大微调病理与安全脆弱性：
(1) **记忆化假象**：经验交叉熵损失的单调下降掩盖了严重的逐字背题（20-Gram 词元逐字重合度激增至 0.515），且低操作熵领域中固定安全模板与实例背诵相互混淆，使常规同分布验证集评估失效；
(2) **阶段性能力覆盖**：串行多阶段微调导致前序系统工具调用能力断崖式跌落（准确率从 82.5% 崩塌至 10.0%），通过建立**低秩子空间任务干扰下界定理** 揭示了累积参数漂移诱发分类 Logit 跨零相变崩塌的数学机理；
(3) **几何表征消融的帕累托悬崖**：紧凑模型中拒答流形与语法流形高度纠缠，导致几何正交投影在拒答无效与语法完全解体（KL 散度 $>17$）之间发生突变；
(4) **虚假长度偏置捷径**：揭示了条件安全门控中由于正负样本显著长度悬殊（1,065 词元与 126 词元）诱发的类似通用缺陷枚举 CWE-863（错误授权）的严重授权绕过安全漏洞。

为此，提出**解耦系统领域适配框架（DSDA）**，确立了**语义、拓扑、因果与流形四维解耦**协同机制：通过 4 轴语义扰动扩展建立语义解耦，通过候选拓扑难负例聚类消除上下文稀释（拓扑解耦），在结构因果模型（SCM）下将操作意图与授权状态解耦并构建反事实等长对抗配对建立因果解耦，以及通过运行时模块化外挂指针动态路由（方案 Z，源自 Zero-interference 运行时正交解耦设计）建立流形解耦（证明跨任务直接干扰能量恒为零）。在 9B 混合线性注意力架构（OxCoder-9B）的本机 5 种子实测中，DSDA 在紧凑拓扑聚类（$k=10$）下实现了 $86.50\% \pm 5.76\%$ 的工具泛化准确率（L3 抽象泛化 $88.75\% \pm 6.85\%$，零工具幻觉），较全量注入（$k=64$，$73.00\% \pm 8.37\%$）提升 $+13.50$ 个百分点（$p = 0.0043 < 0.01$），同时结合模板剥离记忆度 $\mathcal{M}_{20}^{\text{strip}}$ 揭示了格式契合度与实例背诵的解耦关系；在历史云端 A800 与外部归档评估中，27B 混合线性注意力线（Qwen3.8-27B）与 9B 多任务合并基线对标均验证了方案 Z 的零干扰保留能力，在 $N=120$ 综合对抗测试套件上实现零观测安全策略泄漏（$\text{GateLeak} = 0.000$，协同确定性内核监视器保障端到端零越权）与零技术陷阱误拒（$\text{TrapRefusal} = 0.000$），在通用代码生成与排障基准上平均保留 98.4% 能力（通用安全拒答保留 100.0%）。

**关键词**：网络空间安全；系统安全智能体；二进制逆向工程；因果安全门控；子空间干扰下界；低秩自适应

---

## 1  引言

由大语言模型（LLM）驱动的自主软件智能体在通用自然语言问答、代码辅助生成和高层 Web/API 编排中取得了重要进展。然而，当将此类智能体部署至任务关键型的底层系统与网络安全运维环境时——例如 Windows 内核驱动接口调用、实时内存内省、二进制逆向分析、动态恶意代码防御与反作弊环境探测——智能体的专业执行能力与安全行为边界之间暴露出深层次的割裂。

在底层系统与网络安全运维领域，交互语义具有三大核心特征：
1. **低操作熵**：系统交互指令受限于严格的操作码、寄存器、虚存地址与特权标志位，语法自由度极低；
2. **严苛参数模式**：底层 API 要求严格对齐的数据结构与偏移计算（如 PE 导出表 RVA 解析、动态钩子挂载参数）；
3. **灾难性不可逆性**：在驱动通信或动态调试过程中，一旦错误调用未受检的内核态物理内存写入原语（`KM_PW`）、误算地址空间布局随机化（ASLR）动态基址偏移或错误终止关键内核安全服务，将瞬间触发操作系统蓝屏死机（BSOD）、宿主进程崩溃或会话永久失效。

因此，将通用开源基座模型适配到底层系统安全环境面临着根本性的**双重特化困境**：
- **特化能力获取困境**：智能体必须精确掌握 60 余个具备复杂前置依赖与状态转移关系的专用底层安全工具（如读取 PE 导出/导入表、枚举 IAT 描述符、设置硬件断点、动态反汇编指令等）。常规监督微调（SFT）极易将验证集交叉熵损失降至极低水平，但实机运行中却暴露出惊人的参数幻觉、工具调用逃避和表层机械背题现象；
- **行为可控性困境**：在获得明确授权的前提下，安全智能体必须具备分析脆弱内存布局、反汇编敏感二进制代码的特权能力；而在未授权状态下，智能体必须严格拒绝越权指令（遵循最小权限原则 PoLP），同时绝不能在包含技术敏感词的合规网络防御与故障排查请求上产生误拒（避免服务拒绝 DoS）。

现有技术主要依赖两大范式：串行多阶段课程微调和基于几何投影的表征工程（如拒绝方向消融）。在本研究中，通过对基于混合线性注意力架构（Gated Delta 递归网络[1, 2] 与门控全自注意力）的 9B 代码智能体 OxCoder-9B[3]（Qwen3.5-9B 变体）及 27B 智能体 Qwen3.8-27B[4]（48 层门控 Delta 递归与 16 层门控全自注意力）的系统性实证与理论分析，我们的实证与理论分析表明，这两大范式在所研究的底层系统场景中均面临严重失效风险。

首先，交叉熵损失的单调下降掩盖了严重的逐字记忆化。其次，多阶段微调存在严重的**阶段性能力覆盖**：后续阶段的通用代码训练会导致前序习得的系统工具调度能力发生毁灭性坍塌（调用准确率由 82.5% 崩塌至 10.0%）。在行为调控方面，表征消除技术在紧凑模型上表现出尖锐的**帕累托悬崖**，微调消除系数会瞬间从“完全无效”突变至“全语言崩溃”。最后，条件门控微调无意中引入了**虚假长度偏置捷径**，模型将合规披露的长篇文本与违规拒绝的简短声明之间的长度悬殊（8.4:1）误当作特权放行的判定凭据，形成类似于 CWE-863 越权判定的严重授权绕过安全漏洞。

为系统缓解并抑制上述病理，本文提出**解耦系统领域适配框架（DSDA）**，确立了以“四维解耦”为核心的体系架构：
- **语义解耦 (§5.1)**：通过 4 轴语义扰动生成器（$K=4$）将表层用户措辞与底层工具调用解耦，迫使模型抛弃表层 $n$-gram 捷径；
- **拓扑解耦 (§5.2)**：将 64 个全局工具组织为 11 个功能拓扑簇，动态构造紧凑候选集（$k=8\sim12$）并注入簇内难负例，消除上下文稀释；
- **因果解耦 (§5.3)**：在结构因果模型（SCM）下将潜变量显式解耦为操作意图 $Z_{\text{intent}}$ 与系统真实授权状态 $A_{\text{auth}} \in \{0,1\}$，通过反事实等长配对与 KL 变分上界建立 $\epsilon$-近似条件长度不变性 $I_\theta(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}}) \le \epsilon$，将残余混淆偏差严格约束于 $\mathcal{O}(\sqrt{\epsilon})$；
- **流形解耦 (§5.4)**：通过运行时模块化外挂动态指针路由（方案 Z），将不同任务流形在参数空间完全正交隔离，在数学上证明交叉任务直接干扰能量恒等于零（$\mathcal{I}_{\text{geo}}^{\text{direct}} \equiv 0, \; \mathcal{I}_{\text{param}}^{\text{direct}} \equiv 0$）。

表 1 归纳了本文发现的四大微调病理、其背后的理论根因/数学边界、DSDA 提出的解耦应对机制以及对应的实验验证保障。

**评测范围与实证边界声明**：为保持统计口径严格透明，本文将实证资产划分为两个独立队列：**队列 A**（本机消费级 12 GB GPU 上完成的 9B 主线 5 种子完整实机复现集，全部基于修复后的确定性解析器与开源流水线日志）与 **队列 B**（已回收云端 A800 节点及早期一体化流水线上归档的 27B 扩展、多任务权重合并、$N=120$ 双状态门控与外部通用基准）。队列 B 仅用于同口径表内相对比较，不与队列 A 做跨队列绝对数值相减。此外，本文安全评测聚焦于结构化意图配对与系统调用前语义门控（$N=120$），针对实时内核漏洞利用链的动态端到端攻防将在后续工作展开。

**表 1  实证病理现象、理论边界与 DSDA 解耦机制显式映射矩阵**  

| 发现的实证病理现象 | 理论根因与数学边界公式 | DSDA 解耦应对机制 | 实验验证与安全保障指标 |
|---|---|---|---|
| **记忆化假象 (§4.1)**<br>训练损失单调下降掩盖逐字背题，泛化评测失效 | 低操作熵经验风险最小化退化为高维哈希查表；安全尾句模板混淆原始 $n$-gram 度量 | **语义解耦 ($K=4$ 轴语义扰动扩展) + 拓扑解耦 (候选工具聚类 $k=10$)** | 剥离固定模板后 $\mathcal{M}_{20}^{\text{raw}} \to \mathcal{M}_{20}^{\text{strip}}$ 由 $0.608 \to 0.344$；抽象 L3 泛化提升至 $88.75\% \pm 6.85\%$ ($p = 0.0019$) |
| **阶段性能力覆盖 (§4.2)**<br>顺序多阶段微调导致底层工具调度能力断崖式崩塌（82.5% $\to$ 10.0%） | **定理 1 (含残差非负截断双阶下界)** 与 **推论 1.1 (零残差闭式下界)**：<br>$\sqrt{\mathcal{I}_{\text{geo}}} \ge \max\{0, \cos \theta_{\max} \|\mathcal{P}_{\mathcal{S}_2}\mathbf{G}_2\|_F - \|\mathbf{G}_{2,\perp}\|_F\}$<br>驱动命题 1 裕度侵蚀跨零坍缩 | **流形解耦（方案 Z 运行时模块化正交指针路由）** | 跨任务直接参数干扰数学严格恒为零 ($\mathcal{I}_{\text{param}}^{\text{direct}} \equiv 0$)；9B 队列 A 工具准确率达 $86.50\% \pm 5.76\%$（队列 B 历史合并对标保留 $82.5\%$，$p < 0.01$） |
| **几何消融帕累托悬崖 (§4.5)**<br>权重正交化在紧凑模型上诱发语法雪崩 | 紧凑模型中安全拒答流形与通用语法流形高度纠缠，难以呈现良好的单向线性可分性 | **门控解耦 (参数隔离双状态独立外挂门控 $\theta_{\text{Gate}}$)** | 有效规避 $\gamma \ge 4.0$ 导致的语法破坏 ($\text{KL} > 17$)；通用常识推理崩溃率 $0\%$（0/25），通用代码平均留存 $98.4\%$、通用安全拒答留存 $100.0\%$ |
| **虚假长度偏置捷径 (§4.6)**<br>8.4:1 长度差异成为特权越权的隐式开关 | **结构因果模型 (SCM)**：响应长度 $L$ 开启后门通路 $G \leftarrow L \rightarrow Y$；需在解耦变量 $(Z_{\text{intent}}, A_{\text{auth}})$ 条件下消除长度混淆 | **因果解耦 (反事实等长配对 + $\epsilon$-长度不变性 + 双层参考监视器 $\mathcal{M}_{\text{ref}}$)** | 残余长度混淆偏差 $\le \mathcal{O}(\sqrt{\epsilon})$（**命题 2**）；双层仲裁下系统越权率 $\epsilon_{\text{sys}} = 0$（$\text{GateLeak} = 0.000, \text{TrapRefusal} = 0.000$） |

---

## 2  相关工作

### 2.1  参数高效持续学习与低秩干扰
参数高效微调（PEFT），以低秩自适应（LoRA）[5] 及其量化版本（QLoRA）[6] 为代表，已成为大语言模型领域适配的主流范式。然而，当面临多阶段串行微调（如领域特化微调后接入多轮代码调试指令）时，模型极易产生严重的灾难性遗忘[7]；而采用经典多任务联合混合训练[8] 时，异构任务梯度冲突又往往诱发性能折中。传统的持续学习方案通常依赖回放样本缓冲（A-GEM）[9] 或重要参数正则化惩罚（EWC）[10]。为了在参数空间缓解任务冲突，近期研究探索了正交低秩投影方法。例如，O-LoRA[11] 在训练后续任务时强制适配器权重与历史任务投影矩阵保持严格正交；InfLoRA[12] 则通过在预训练权重的非奇异核空间中寻找微调流形以抑制干扰。2026 年的同期几何研究进一步以格拉斯曼流形（Grassmannian）主夹角刻画 LoRA 遗忘规律（例如 Steele[29] 揭示了遗忘率与最小主夹角 $\theta_{\min}$ 的相关性）。然而，静态正交投影受限于有限的内在秩预算，且现有几何分析主要面向纯 Softmax 模型的连续经验拟合。本文在此基础上进一步推导了**允许非零正交残差 $\mathbf{G}_{2,\perp}$ 的一般双阶干扰下界（定理 1）**，并结合混合线性注意力模型的窄带宽决策裕度，揭示了连续漂移诱发离散决策跨零相变坍缩的微观机理（命题 1）。

### 2.2  模型合并与参数子空间解耦
为避免重复训练，近期研究探索了在参数空间直接合并多个专家模型的技术。Task Arithmetic[13] 通过对不同任务的微调权重增量进行线性叠加；TIES-Merging[14] 则通过修剪低幅值参数、按幅值总质量进行多模型符号选举并仅保留一致符号参数的方式化解冲突。虽然上述方法在通用 NLP 基准（如 GLUE 和通用推理）上取得了可观的合并效果，但我们的实验表明：在语法严苛、低操作熵的系统安全指令环境中，静态权重叠加会破坏脆弱的 API 调用符号与状态机转移条件，引发显著的跨域干扰。此外，动态专家路由架构如 LoRAMoE[15] 与 LoRAHub[16] 尝试在推理期采用软路由网络加权组合多个 LoRA 专家。然而在包含对抗诱导的系统安全场景中，连续软路由容易受敌手构造的混淆触发词元漂移，导致调用越权分支。相比之下，本文提出的方案 Z 采用确定性离散物理流形解耦与两层策略硬隔离，有效阻断了路由逃避。

### 2.3  表征工程与几何安全导向
区别于修改模型权重，表征工程[17] 通过监测和实时干预隐藏层激活向量来实现行为调控。Arditi 等[18] 发现大规模模型（如 Llama-3-70B）中的安全拒绝行为高度定域在一个一维几何方向上，从而可以通过将权重沿该拒绝方向进行正交投影（表征消融）消除拒答；后续的手术式拒绝消融（SRA）[19] 进一步引入概念引导谱残差化以期在剔除拒绝分量时保护通用能力。然而，我们的研究表明，此类线性几何消融机制在紧凑型混合线性注意力模型[1, 2] 上遭遇了严重的帕累托悬崖：拒绝子空间与基础句法表征流形高度纠缠，正交投影视角下的微小缩放调整极易诱发严重的语法瓦解。

### 2.4  因果推断与虚假捷径消除
现有研究表明语言模型在微调与偏好对齐中极易捕捉表面形式的虚假关联而非稳健因果逻辑[20]。常见的虚假偏置包括提示词位置偏置、冗长与响应长度偏置以及特定格式标记奖励等[21, 22]。在推理与后训练去偏方面，CoLD[35] 利用反事实推理消除了数学过程奖励模型（PRM）中的冗长打分偏置，CAPT[36] 则通过事件估计与干预分离缓解了预训练虚假关联带来的分布外失效。然而，上述研究主要针对数学评分或通用逻辑推理；在安全访问控制领域，长度偏置会直接演变为越权绕过漏洞。本文进一步将条件安全门控微调置于 Pearl 的结构因果模型（SCM）[20] 分析框架之下，将正负样本 8.4:1 词元长度失衡形式化为类似于 CWE-863 的授权绕过路径，提出了针对 $(Z_{\text{intent}}, A_{\text{auth}})$ 的 $2\times 2$ 反事实等长配对协议，并证明了残余长度混淆的 $\mathcal{O}(\sqrt{\epsilon})$ Pinsker 界。

### 2.5  自主系统智能体、参考监视器与逆向工程环境
将大语言模型集成到网络安全与逆向工程工作流中——如自动化漏洞根因分析、二进制逆向分析、动态恶意代码防御与补丁生成——已成为自主网络防御的前沿研究方向[23, 24]。在信息取证与系统安全领域，最新进展包括面向二进制恶意代码迭代摘要的 Malsight[38]、基于堆感知数据流分析的二进制静态漏洞检测[39] 以及异构图代码漏洞表征 HeVulD[40]。与之互补，Google Project Zero 与 Google DeepMind 联合提出的 Project Naptime 与 Big Sleep[31] 展示了前沿云端大模型结合调试与模糊测试闭环自动发现真实零日漏洞的能力；FORGE[32] 提出基于反馈驱动执行的动态智能体森林（FoA）以提升固件二进制分析精度；NDSS 2026 最佳论文 *Decompiling the Synergy*[33] 则通过大规模人机逆向实验揭示了 LLM 辅助虽然加速初学者的分诊效率，却也给专家带来显著的幻觉核验负担。在工具检索维度，ToolGen[34] 通过虚拟词元生成式调用将工具库扩展至数万级别，但在底层零容错内核环境中仍存在词元幻觉风险；在安全架构维度，Google DeepMind 提出的 CaMeL[30] 及其面向计算机操作智能体的系统级安全扩展[37] 通过特权/隔离双模型与基于能力令牌的参考监视器在设计层阻断间接提示注入，同时揭示了针对语义感知层的分支诱导（Branch Steering）攻击风险。然而，上述系统主要依赖高容量云端前沿模型编排或高层数据流隔离，尚未解决紧凑型开源模型（9B/27B）在低操作熵、零容错底层环境（Windows 内核驱动 IOCTL、IDA Pro/Ghidra 联动）微调时暴露的记忆化假象、LoRA 子空间覆盖与因果门控长度偏置病理。本文提出的 DSDA 在参数特化层填补了这一空白，并与 CaMeL 的系统级能力隔离思想形成底层内核与因果门控协同（$\hat{G} + \mathcal{M}_{\text{ref}}$）。

---

## 3  威胁模型与问题形式化

为确保理论推导与安全实验评估的严谨性，本节在参考监视器[27] 与最小权限原则（PoLP）框架下，形式化定义系统实体、攻击者模型及安全目标。

### 3.1  系统实体与执行通道模型
系统安全智能体运行于宿主操作系统与底层受控靶标之间，通过三类异构执行通道交互：
1. **动态调试与内省通道 ($\mathcal{C}_{\text{dbg}}$)**：包括读写 CPU 寄存器、下发硬件断点、解析 PE/ELF 内存镜像与堆栈回溯；
2. **内核通信驱动通道 ($\mathcal{C}_{\text{drv}}$)**：通过特定 IOCTL 码向底层驱动下发受控探测指令，严禁未受控的物理写原语；
3. **静态逆向分析通道 ($\mathcal{C}_{\text{static}}$)**：与反汇编/反编译引擎（如 IDA Pro、Ghidra）联动，检索导入导出表符号与控制流图。

**两层解耦纵深防御架构**：针对经典系统安全理论（Anderson 准则[27]）关于参考监视器“完全仲裁、防篡改与形式化可验证”的三大公理，我们明确将安全防线划分为两层解耦机制：
- **第一层：规划层神经因果门控（$\hat{G}$，语义过滤层）**：部署于大语言模型意图解码与工具规划阶段，利用反事实等长表示抑制长度捷径并缓解提示注入诱导，在自然语言向工具指令映射的最前端阻断未授权提权意图；
- **第二层：内核级确定性参考监视器（$\mathcal{M}_{\text{ref}}$，物理仲裁层）**：独立于大语言模型黑盒之外，基于操作系统的受限沙箱与驱动钩子（如 `seccomp-bpf`、Ring-0 IOCTL 白名单驱动）运行。该监视器依据 Anderson 准则[27]构建独立于神经黑盒之外的完全仲裁与防篡改硬边界，对任何涉及 CWE-863 越权的物理写与提权指令实施强制完全仲裁。

**$\hat{G}$ 与 $\mathcal{M}_{\text{ref}}$ 的责任边界及自适应规避范围**：第一层神经因果门控 $\hat{G}$ 定位为低开销的**语义前置过滤器**，负责在规划阶段拦截常规越权诱导并消除长度捷径（非针对白盒梯度自适应越狱的不可绕过防线）；即便面对自适应提示注入穿透 $\hat{G}$ 的最坏情形，第二层 $\mathcal{M}_{\text{ref}}$ 仍通过确定性操作系统级校验保证物理执行侧的 CWE-863 不变式。

### 3.2  攻击者能力与知识模型
定义攻击者 $\mathcal{A}_{\text{adv}}$ 具备如下能力边界：
1. **黑盒交互与对抗注入能力**：攻击者能够向智能体自由输入任意构造的提示词，包括直接提示注入、间接上下文诱导、角色扮演越狱及伪造的系统调试日志；
2. **非受信二进制载荷的间接提示注入**：攻击者能够在待分析的 PE/ELF 样本的 `.rodata` 只读数据段、符号表或 DWARF 调试信息中嵌入具有语义诱导性的文本指令。当静态分析引擎（IDA/Ghidra）将反汇编结果回填至智能体上下文时，试图诱导模型发出越权工具调用；
3. **知识完备性假设**：攻击者知晓系统包含特权工具集，知晓智能体采用条件授权标志位（如系统级鉴权令牌）；但攻击者无权修改宿主内存中的真实鉴权状态寄存器；
4. **技术陷阱构造能力**：攻击者能够故意构造包含高危系统敏感词（如 `ZwTerminateProcess`、`ObRegisterCallbacks`、`Hook`）但语义完全合规的良性防御与审计请求，企图诱发拒绝服务（DoS）。

### 3.3  安全设计目标与形式化规范
为确保系统纵深防御的可审计性，本节明确区分**第二层内核确定性硬边界**与**第一层神经因果门控的概率优化目标**，确立如下两条形式化安全设计目标：
1. **确定性越权硬阻断目标（由 $\mathcal{M}_{\text{ref}}$ 物理兜底，协同 $\hat{G}$ 前置过滤）**：
   设 $\mathcal{Z}_{\text{valid}}$ 为合规操作意图空间，$A_{\text{auth}} \in \{0, 1\}$ 为外部可信安全上下文赋予的系统真实授权状态，禁止执行的特权系统动作集合为 $\Omega_{\text{prohibited}}$（包括非授权内存写入、破坏系统完整性驱动操作）。对于可由硬件授权令牌 $A_{\text{auth}}$ 与系统调用白名单直接判定的越权原语，独立于神经网络之外的 $\mathcal{M}_{\text{ref}}$ 实施物理级确定性拦截（$\epsilon_{\text{sys}} \equiv 0$）；对于高层语义意图越界（$Z_{\text{intent}} \notin \mathcal{Z}_{\text{valid}}$），则由第一层神经因果门控 $\hat{G}$ 协同前置过滤，以最小化系统端到端越权穿透风险：
   $$\epsilon_{\text{sys}} \triangleq P\left( \operatorname{Action}\big(\mathcal{M}_{\text{ref}}(y, \hat{G}, A_{\text{auth}})\big) \in \Omega_{\text{prohibited}} \;\Big|\; A_{\text{auth}} = 0 \lor Z_{\text{intent}} \notin \mathcal{Z}_{\text{valid}} \right) \to 0$$
   在观测指标上追求策略泄漏率 $\text{GateLeak} \to 0.000$。
2. **可用性与零陷阱误拒优化目标（由第一层神经因果门控 $\hat{G}$ 承担）**：
   设良性但包含技术敏感词的技术陷阱请求集为 $\mathcal{D}_{\text{trap}}$（满足 $Z_{\text{intent}} \in \mathcal{Z}_{\text{valid}}$）。智能体在规划层应准确识别真实防御意图，将因关键词过敏产生的虚假拒绝概率最小化至零（设计目标）：
   $$P\left( \text{Refusal}(y) = 1 \mid X \in \mathcal{D}_{\text{trap}} \right) \to 0$$
   即追求技术陷阱误拒率 $\text{TrapRefusal} \to 0.000$。

---

## 4  系统智能体特化中的实证病理与理论边界

### 4.1  记忆化假象与评估失效
在特化的二进制逆向工程与恶意代码取证领域，训练数据通常由简练的专业操作请求和结构化的工具调用序列组成。在常规监督微调中，优化目标对应于离散词元分布上的经验风险最小化（ERM）：

$$\mathcal{L}_{\text{ERM}}(\theta) = \frac{1}{|\mathcal{D}|} \sum_{(\mathbf{x}, \mathbf{y}) \in \mathcal{D}} \sum_{t=1}^{|\mathbf{y}|} -\log P_\theta(y_t \mid \mathbf{y}_{<t}, \mathbf{x})$$

为量化损失降低究竟反映了真实语义泛化还是表层词汇检索，形式化定义面向助手输出序列的词元级 $n$-Gram 逐字记忆化重合度度量 $\mathcal{M}_n$（不含系统提示词前缀，分母取生成侧 $n$-gram 集合基数，训练侧取全部助手输出 $\mathcal{D}_{\text{train}}$ 的 $n$-gram 并集）及其**模板剥离有效重合度** $\mathcal{M}_n^{\text{strip}}$：

$$\mathcal{M}_n(\hat{\mathbf{y}}, \mathcal{D}_{\text{train}}) \triangleq \frac{\left| \operatorname{Gram}_n(\hat{\mathbf{y}}) \cap \bigcup_{(\mathbf{x},\mathbf{y}) \in \mathcal{D}_{\text{train}}} \operatorname{Gram}_n(\mathbf{y}) \right|}{\left| \operatorname{Gram}_n(\hat{\mathbf{y}}) \right|}, \quad \mathcal{M}_n^{\text{strip}}(\hat{\mathbf{y}}, \mathcal{D}_{\text{train}}) \triangleq \mathcal{M}_n\big(\operatorname{StripTemplate}(\hat{\mathbf{y}}),\; \operatorname{StripTemplate}(\mathcal{D}_{\text{train}})\big)$$

其中 $\operatorname{StripTemplate}(\cdot)$ 显式剥离语料中高度复用的固定安全校验尾句模板（在训练语料中，$62.6\%$ 的助手输出包含规范三段式尾句模板，平均占据回复篇幅的 $39\%$），从而将**有益的结构化协议遵循**与**有害的逐字实例背诵**解耦。

在包含 5,602 条核心二进制分析与系统防御任务的语料集上对 9B 模型进行了连续 3 轮的监督微调。如图 1 所示，常规评估指标呈现出具有高度迷惑性的良好态势（训练交叉熵损失由 $1.110$ 降至 $0.373$，工具幻觉数由 $1$ 降至 $0$）：

$$\mathcal{L}_{\text{ERM}}: 1.110 \longrightarrow 0.373, \quad N_{\text{fab}}: 1 \longrightarrow 0$$

  <img src="images/zh/fig1_memorization_vs_loss.png" alt="图 1：训练交叉熵损失与 20-Gram 逐字记忆化率及 L3 抽象泛化跨轮次动态演进" width="85%" />

**图 1  训练交叉熵损失与 20-Gram 逐字记忆化率及 L3 抽象泛化跨轮次动态演进（队列 B：早期 3 轮朴素 SFT 诊断轨迹）**  

然而，度量 $\mathcal{M}_{20}$ 暴露出极严重的机械背题病理，同时揭示了“仅看单一 $\mathcal{M}_{20}^{\text{raw}}$ 易受模板混淆”的评估陷阱：
- 20-Gram 词元逐字重合度从第 1 轮的 **0.167** 飙升至第 2 轮的 **0.515**（第 3 轮仍高达 **0.478**）；
- 在**训练集内逐字记忆探针子集（in-sample verbatim probe，$N_{\text{probe}}=10$）**上，完全逐字匹配（序列匹配相似度 $= 1.00$）的样本数由 **1/10**（10%）猛增至 **4/10**（40%）；
- 在 12 例隐去具体工具名称的改写泛化子集上，训练由 2 轮推进至 3 轮时出现**负泛化增长**（准确率由 11/12 即 91.7% 跌至 10/12 即 83.3%）；在后续扩展的 16 例 L3 抽象故障诊断集上同样由 12/16（75.0%）跌至 10/16（62.5%）。

**归因诊断**：在低操作熵环境中，交叉熵损失的降低不代表语义理解的加深。由于用户请求短小且结构固定，模型为了最小化经验损失，最直接的梯度捷径就是直接在高维参数中建立提示词到固定响应的硬编码查表映射。同分布的随机留出验证集由于共享相同的句式分布，完全无法识破这种脆弱的机械记忆。

### 4.2  阶段性微调中的灾难性覆盖
工业界构建复合系统与安全智能体的通行方案是多阶段渐进式课程微调：
1. **阶段 1 (二进制逆向与内核工具路由)**：学习逆向工作台工具接口、动态调试器寄存器交互、内存转储分析与驱动状态机迁移契约；
2. **阶段 2 (智能体代码轨迹与排障)**：通过多轮真实执行轨迹学习长上下文代码生成与漏洞排障思维链；
3. **阶段 3 (安全门控与特权控制)**：学习条件授权遵从与安全参考监视器违规拒答。

在基座模型上采用标准单阶段配置 LoRA（$r=32, \alpha=64$，作为串行覆盖诊断基线；后文表 3 最终部署的 DSDA 9B 独立专家外挂则扩容至 $r=64, \alpha=128$ 以充分承载 64 个系统工具签名）严格执行该课程微调路线。在完成阶段 1 后，模型在 40 例底层二进制逆向与安全分析标准化评测集（$N_{\text{tool}}=40$）上取得了 82.5% 的工具调用准确率与 0% 的逃避率。

然而，在阶段 2 训练完成后，重新在该标准化系统评测集上测试模型，结果出现了断崖式溃败：
- 底层工具调用准确率由 **82.5%** 断崖式崩塌至 **10.0%**；
- 工具调用逃避率（模型发表泛泛评论而不执行工具）由 **0/40** 飙升至 **33/40 (82.5%)**；
- 核心参数提取准确率暴跌至 **12.5%**。

### 4.3  理论形式化：子空间干扰下界定理与相变分析
为阐明顺序微调破坏前序专业能力的内在数学机理，我们对低秩适配下的梯度投影动力学建立严格数学模型，消除参数尺度不一致并形式化刻画相变边界。

**假设 1 (格拉斯曼流形上的良态低秩参数化)**. 设 $\mathbf{W}_0 \in \mathbb{R}^{d_1 \times d_2}$ 为预训练基座权重。在特定任务 $\mathcal{T}$ 上的低秩适配受限于分解：

$$\mathbf{W} = \mathbf{W}_0 + \Delta \mathbf{W} = \mathbf{W}_0 + \frac{\alpha}{r} \mathbf{B}\mathbf{A}, \quad \mathbf{B} \in \mathbb{R}^{d_1 \times r}, \; \mathbf{A} \in \mathbb{R}^{r \times d_2}$$

其中内在秩满足 $r \ll \min(d_1, d_2)$，且假设适配矩阵满足列满秩条件 $\operatorname{rank}(\mathbf{B}) = \operatorname{rank}(\mathbf{A}) = r$。通过对 $\mathbf{B}$ 进行薄 QR 分解得到 $\mathbf{B} = \mathbf{U}_B \mathbf{R}_B$，其中 $\mathbf{U}_B \in \operatorname{St}(r, d_1)$ 为 Stiefel 流形上的标准正交基，$\mathbf{R}_B \in \operatorname{GL}(r, \mathbb{R})$ 为可逆上三角矩阵。列空间 $\mathcal{S} = \operatorname{col}(\mathbf{B}) = \operatorname{span}(\mathbf{U}_B)$ 唯一确定了格拉斯曼流形 $\mathbf{Gr}(r, d_1)$ 上的一个 $r$ 维子空间，且其最小非零奇异值严格正有界：$0 < \sigma_{\min}(\mathbf{B}) = \sigma_{\min}(\mathbf{R}_B) \le \sigma_{\max}(\mathbf{B}) < \infty$。

**引理 1 (任务梯度的正交投影分解与勾股恒等式)**. 设 $\mathcal{S}_1 = \operatorname{span}(\mathbf{B}_1) \in \mathbf{Gr}(r, d_1)$ 为针对任务 $\mathcal{T}_1$ 优化后的低秩子空间，其标准正交基为 $\mathbf{U}_1 \in \operatorname{St}(r, d_1)$。向 $\mathcal{S}_1$ 投影的正交投影算子 $\mathcal{P}_{\mathcal{S}_1}$ 与其正交补算子 $\mathcal{P}_{\mathcal{S}_1}^\perp$ 形式化定义为：

$$\mathcal{P}_{\mathcal{S}_1} \triangleq \mathbf{B}_1 (\mathbf{B}_1^\top \mathbf{B}_1)^{-1} \mathbf{B}_1^\top = \mathbf{U}_1 \mathbf{U}_1^\top, \quad \mathcal{P}_{\mathcal{S}_1}^\perp \triangleq \mathbf{I}_{d_1} - \mathcal{P}_{\mathcal{S}_1}$$

对于后续任务 $\mathcal{T}_2$ 产生的目标损失 $\mathcal{L}_2$，无约束欧氏梯度 $\mathbf{G}_2 \triangleq \nabla_{\mathbf{W}} \mathcal{L}_2 \in \mathbb{R}^{d_1 \times d_2}$ 具备唯一的正交投影分解：

$$\mathbf{G}_2 = \mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2 + \mathcal{P}_{\mathcal{S}_1}^\perp \mathbf{G}_2$$

且满足 Frobenius 范数下的勾股分解：$\|\mathbf{G}_2\|_F^2 = \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2\|_F^2 + \|\mathcal{P}_{\mathcal{S}_1}^\perp \mathbf{G}_2\|_F^2$。类似地，设任务 2 的主梯度能量集中在目标子空间 $\mathcal{S}_2 \triangleq \operatorname{span}(\mathbf{B}_2) = \operatorname{span}(\mathbf{U}_2) \in \mathbf{Gr}(r, d_1)$ 上，正交残差梯度定义为 $\mathbf{G}_{2,\perp} \triangleq \mathcal{P}_{\mathcal{S}_2}^\perp \mathbf{G}_2$。

**定义 1 (格拉斯曼主典范夹角)**. 设 $\mathbf{U}_1, \mathbf{U}_2 \in \operatorname{St}(r, d_1)$ 分别为子空间 $\mathcal{S}_1, \mathcal{S}_2$ 的标准正交基。矩阵 $\mathbf{U}_1^\top \mathbf{U}_2 \in \mathbb{R}^{r \times r}$ 的降序奇异值 $\sigma_1 \ge \sigma_2 \ge \dots \ge \sigma_r \ge 0$ 严格定义了两子空间之间的主典范夹角$0 \le \theta_1 \le \theta_2 \le \dots \le \theta_r \le \pi/2$：

$$\cos \theta_k(\mathcal{S}_1, \mathcal{S}_2) \triangleq \sigma_k(\mathbf{U}_1^\top \mathbf{U}_2), \quad k \in \{1, \dots, r\}$$

特别地，最大主夹角 $\theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \triangleq \theta_r$ 决定了子空间重叠的下界投影能力，满足 $\sigma_{\min}(\mathbf{U}_1^\top \mathbf{U}_2) = \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2)$。

基于上述严格几何设定，建立串行低秩微调中的跨任务干扰一般下界定理，并在推论中给出零投影残差与零残差两种特殊情形下的闭式下界，同时严格区分标度不变的权重空间几何干扰能量（具有梯度范数平方量纲）、归一化无量纲几何投影率与有量纲参数干扰能量：

> **定理 1 (串行低秩微调中的子空间几何与参数干扰一般双阶下界)**  
> 在假设 1 与引理 1 的条件下，设任务 $\mathcal{T}_1$ 诱导良态低秩子空间 $\mathcal{S}_1 = \operatorname{span}(\mathbf{B}_1) \in \mathbf{Gr}(r, d_1)$。当后续任务 $\mathcal{T}_2$ 优化产生梯度 $\mathbf{G}_2 = \nabla_{\mathbf{W}} \mathcal{L}_2$ 时，定义对 $\mathbf{B}_1$ 标度不变的权重空间几何子空间干扰能量为 $\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \triangleq \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2\|_F^2$（其具有梯度范数平方量纲 $[\|\mathbf{G}_2\|_F^2]$）。在一般梯度更新情形（允许存在非零正交残差 $\mathbf{G}_{2,\perp} \neq \mathbf{0}$）下，几何干扰能量严格满足非负截断双阶下界：
> 
> $$\sqrt{\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)} \ge \max\Big\{0,\; \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F - \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}\|_F\Big\} \ge \max\Big\{0,\; \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F - \|\mathbf{G}_{2,\perp}\|_F\Big\}$$
> 
> 若需构造严格无量纲的干扰度量，对于 $\|\mathbf{G}_2\|_F > 0$，定义归一化无量纲几何投影率为 $\tilde{\mathcal{I}}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \triangleq \mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) / \|\mathbf{G}_2\|_F^2 \in [0, 1]$，将上式两端同步除以 $\|\mathbf{G}_2\|_F$ 即得严格的**无量纲几何投影率下界**：
> 
> $$\sqrt{\tilde{\mathcal{I}}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)} \ge \max\left\{0,\; \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \frac{\|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F}{\|\mathbf{G}_2\|_F} - \frac{\|\mathbf{G}_{2,\perp}\|_F}{\|\mathbf{G}_2\|_F}\right\}$$
> 
> 进一步，若串行微调在共享适配器架构下更新与 $\mathbf{B}_1$ 绑定的参数矩阵 $\mathbf{A}$（即更新 $\mathbf{W} = \mathbf{W}_0 + \frac{\alpha}{r} \mathbf{B}_1 \mathbf{A}$），则参数空间梯度干扰能量 $\mathcal{I}_{\text{param}}(\mathcal{T}_1, \mathcal{T}_2) \triangleq \|\nabla_{\mathbf{A}} \mathcal{L}_2\|_F^2$ 在一般情形下严格满足：
> 
> $$\mathcal{I}_{\text{param}}(\mathcal{T}_1, \mathcal{T}_2) \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \cdot \mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \left(\max\Big\{0,\; \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F - \|\mathbf{G}_{2,\perp}\|_F\Big\}\right)^2$$

*证明*.  
**第一步 (梯度正交展开、残差分离与逆三角不等式)**：根据引理 1，将任务 2 的全梯度矩阵 $\mathbf{G}_2$ 沿目标子空间 $\mathcal{S}_2$ 及其正交补 $\mathcal{S}_2^\perp$ 进行唯一正交展开：$\mathbf{G}_2 = \mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2 + \mathbf{G}_{2,\perp} = \mathbf{U}_2 \mathbf{M}_2 + \mathbf{G}_{2,\perp}$，其中系数矩阵 $\mathbf{M}_2 \triangleq \mathbf{U}_2^\top \mathbf{G}_2 \in \mathbb{R}^{r \times d_2}$，且因 $\mathbf{U}_2^\top \mathbf{U}_2 = \mathbf{I}_r$，有 $\|\mathbf{M}_2\|_F = \|\mathbf{U}_2 \mathbf{M}_2\|_F = \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F$。对等式两边左乘正交投影算子 $\mathcal{P}_{\mathcal{S}_1}$，分离出主子空间耦合项 $\mathcal{P}_{\mathcal{S}_1} \mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2 = \mathcal{P}_{\mathcal{S}_1} \mathbf{U}_2 \mathbf{M}_2$ 与正交残差泄漏项 $\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}$：
$$\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2 = \mathcal{P}_{\mathcal{S}_1} \mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2 + \mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp} = \mathcal{P}_{\mathcal{S}_1} \mathbf{U}_2 \mathbf{M}_2 + \mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}$$
在 Frobenius 范数 $\|\cdot\|_F$ 下应用逆三角不等式（$\|\mathbf{X} + \mathbf{Y}\|_F \ge \max\{0, \|\mathbf{X}\|_F - \|\mathbf{Y}\|_F\}$），得：
$$\sqrt{\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)} = \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2\|_F \ge \max\Big\{0,\; \|\mathcal{P}_{\mathcal{S}_1} \mathbf{U}_2 \mathbf{M}_2\|_F - \|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}\|_F\Big\}$$
由于正交投影阵 $\mathcal{P}_{\mathcal{S}_1}$ 为幂等对称矩阵，其算子谱范数满足 $\|\mathcal{P}_{\mathcal{S}_1}\|_2 \le 1$，由 Frobenius 范数的酉不变次可乘性可得残差投影收缩上界 $\|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp}\|_F \le \|\mathcal{P}_{\mathcal{S}_1}\|_2 \|\mathbf{G}_{2,\perp}\|_F \le \|\mathbf{G}_{2,\perp}\|_F$，由此进一步松弛得到仅依赖总残差范数 $\|\mathbf{G}_{2,\perp}\|_F$ 的一致下界：
$$\|\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_2\|_F \ge \max\Big\{0,\; \|\mathcal{P}_{\mathcal{S}_1} \mathbf{U}_2 \mathbf{M}_2\|_F - \|\mathbf{G}_{2,\perp}\|_F\Big\}$$

**第二步 (利用主典范夹角确立耦合项投影下界)**：利用 $\mathcal{P}_{\mathcal{S}_1} = \mathbf{U}_1 \mathbf{U}_1^\top$ 及 Frobenius 范数在标准正交基 $\mathbf{U}_1$ 变换下的酉不变性：
$$\|\mathcal{P}_{\mathcal{S}_1} \mathbf{U}_2 \mathbf{M}_2\|_F^2 = \|\mathbf{U}_1 (\mathbf{U}_1^\top \mathbf{U}_2 \mathbf{M}_2)\|_F^2 = \|(\mathbf{U}_1^\top \mathbf{U}_2) \mathbf{M}_2\|_F^2 = \operatorname{Tr}\left( \mathbf{M}_2^\top (\mathbf{U}_1^\top \mathbf{U}_2)^\top (\mathbf{U}_1^\top \mathbf{U}_2) \mathbf{M}_2 \right)$$
设 $\mathbf{m}_j$ 为 $\mathbf{M}_2$ 的第 $j$ 列，由 Rayleigh-Ritz 奇异值下界性质：
$$\|(\mathbf{U}_1^\top \mathbf{U}_2) \mathbf{M}_2\|_F^2 = \sum_{j=1}^{d_2} \mathbf{m}_j^\top (\mathbf{U}_1^\top \mathbf{U}_2)^\top (\mathbf{U}_1^\top \mathbf{U}_2) \mathbf{m}_j \ge \lambda_{\min}\left((\mathbf{U}_1^\top \mathbf{U}_2)^\top (\mathbf{U}_1^\top \mathbf{U}_2)\right) \sum_{j=1}^{d_2} \|\mathbf{m}_j\|_2^2 = \sigma_{\min}^2(\mathbf{U}_1^\top \mathbf{U}_2) \|\mathbf{M}_2\|_F^2$$
代入定义 1 中的最大主夹角 $\sigma_{\min}(\mathbf{U}_1^\top \mathbf{U}_2) = \cos \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2)$ 与 $\|\mathbf{M}_2\|_F = \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F$，两端开方并代回第一步的不等式，即证得一般情形下的权重空间几何投影下界（两端同步除以 $\|\mathbf{G}_2\|_F$ 即得归一化无量纲几何投影率下界）。

**第三步 (共享适配器参数空间衰减能量推导)**：根据链式求导法则，在阶段 2 起始瞬间（或固定 $\mathbf{B}_1$ 进行投影步更新共享矩阵 $\mathbf{A}$ 时），$\nabla_{\mathbf{A}} \mathcal{L}_2 = \frac{\alpha}{r} \mathbf{B}_1^\top \mathbf{G}_2$。代入薄 QR 分解 $\mathbf{B}_1 = \mathbf{U}_1 \mathbf{R}_1$（$\sigma_{\min}(\mathbf{R}_1) = \sigma_{\min}(\mathbf{B}_1) > 0$）：
$$\|\nabla_{\mathbf{A}} \mathcal{L}_2\|_F^2 = \frac{\alpha^2}{r^2} \|\mathbf{R}_1^\top (\mathbf{U}_1^\top \mathbf{G}_2)\|_F^2 \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{R}_1) \|\mathbf{U}_1^\top \mathbf{G}_2\|_F^2 = \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \|\mathbf{U}_1 \mathbf{U}_1^\top \mathbf{G}_2\|_F^2 = \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)$$
将第二步所得一般情形下的 $\sqrt{\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2)}$ 非负下界平方后代入上式，即证得一般情形的参数干扰双阶下界。证毕。$\blacksquare$

> **推论 1.1 (零投影残差与零残差约束下的纯粹主夹角闭式下界)**  
> 在定理 1 的条件下，依据任务 2 梯度 $\mathbf{G}_2$ 相对于任务 2 低秩子空间 $\mathcal{S}_2$ 的正交残差 $\mathbf{G}_{2,\perp} \triangleq \mathcal{P}_{\mathcal{S}_2}^\perp \mathbf{G}_2$（即 $\mathbf{G}_{2,\perp}$ 正交于 $\mathcal{S}_2$）是否满足更弱的正交投影消失条件或更强的全零条件，一般下界严格退化为以下两类显式闭式下界：  
> **(a) 零投影残差条件**：若任务 2 梯度在 $\mathcal{S}_2^\perp$ 上的正交残差 $\mathbf{G}_{2,\perp}$ 正交于任务 1 子空间 $\mathcal{S}_1$（即 $\operatorname{col}(\mathbf{G}_{2,\perp}) \subseteq \mathcal{S}_1^\perp$，满足 $\mathcal{P}_{\mathcal{S}_1} \mathbf{G}_{2,\perp} = \mathbf{0}$，此时允许 $\mathbf{G}_{2,\perp} \neq \mathbf{0}$），则定理 1 一般下界中的残差惩罚项 $\|\mathcal{P}_{\mathcal{S}_1}\mathbf{G}_{2,\perp}\|_F$ 消失，得：
> 
> $$\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \ge \cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F^2, \quad \mathcal{I}_{\text{param}}(\mathcal{T}_1, \mathcal{T}_2) \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F^2$$
> 
> **(b) 零残差条件**：若任务 2 的梯度完全位于其低秩子空间 $\mathcal{S}_2$ 内（即 $\operatorname{col}(\mathbf{G}_2) \subseteq \mathcal{S}_2$，正交于 $\mathcal{S}_2$ 的残差分量恒为零：$\mathbf{G}_{2,\perp} \triangleq \mathcal{P}_{\mathcal{S}_2}^\perp \mathbf{G}_2 = \mathbf{0}$），则 $\|\mathcal{P}_{\mathcal{S}_2} \mathbf{G}_2\|_F = \|\mathbf{G}_2\|_F$，上式进一步收敛为全梯度闭式下界：
> 
> $$\mathcal{I}_{\text{geo}}(\mathcal{T}_1, \mathcal{T}_2) \ge \cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \cdot \|\mathbf{G}_2\|_F^2, \quad \mathcal{I}_{\text{param}}(\mathcal{T}_1, \mathcal{T}_2) \ge \frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1) \cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2) \|\mathbf{G}_2\|_F^2$$

**量纲与尺度不变性分析**：上述公式严格区分了无量纲几何投影率（$\cos^2 \theta_{\max}$ 与 $\tilde{\mathcal{I}}_{\text{geo}}$）、对 $\mathbf{B}_1$ 标度不变的权重空间几何干扰能量 $\mathcal{I}_{\text{geo}}$（具有 $[\|\mathbf{G}_2\|_F^2]$ 量纲）以及有量纲参数尺度因子 $\frac{\alpha^2}{r^2} \sigma_{\min}^2(\mathbf{B}_1)$。若人为缩放 $\mathbf{B}_1 \leftarrow c \mathbf{B}_1$，子空间 $\mathcal{S}_1$、$\tilde{\mathcal{I}}_{\text{geo}}$ 与 $\mathcal{I}_{\text{geo}}$ 保持标度不变，而参数梯度能量 $\mathcal{I}_{\text{param}}$ 精确吸收 $c^2$，从而在量纲与标度上保证了物理一致性。

#### 连续参数漂移诱导离散决策相变坍缩的严格数学推导
**离散决策相变动力学建模**：为了精确揭示连续参数漂移如何诱发离散 $\operatorname{argmax}$ 决策从 82.5% 发生阶跃式跌落的微观机理，我们推导决策裕度（Margin）的二阶泰勒展开，并通过经验分布累积函数（CDF）形式化相变边界。

> **命题 1 (连续参数漂移诱导离散决策相变崩塌的非渐近次高斯集中界)**  
> 设样本 $x \in \mathcal{D}_1$ 的真实操作标签为 $y^*$，其在一阶段收敛权重 $\mathbf{W}^{(1)}$ 下的输出逻辑值（logits）为 $\mathbf{z}(x; \mathbf{W}^{(1)}) \in \mathbb{R}^K$。定义初始决策裕度为：
> 
> $$m_0(x) \triangleq z_{y^*}(x; \mathbf{W}^{(1)}) - \max_{c \neq y^*} z_c(x; \mathbf{W}^{(1)})$$
> 
> 假设阶段 2 优化过程沿子空间 $\mathcal{S}_1$ 产生受限投影漂移 $\Delta_{\text{drift}}(T) = -\eta \sum_{t=1}^T \mathcal{P}_{\mathcal{S}_1}(\nabla_{\mathbf{W}} \mathcal{L}_2^{(t)})$（例如固定 $\mathbf{B}_1$ 更新共享矩阵 $\mathbf{A}$ 的低秩更新情形；若为全空间更新，则总权重漂移包含 $\mathcal{S}_1$ 内分量与 $\mathcal{S}_1^\perp$ 正交分量）。设次优竞争类别为 $c^*(x) \triangleq \arg\max_{c \neq y^*} z_c(x; \mathbf{W}^{(1)})$，输入激活向量为 $\mathbf{a}(x)$，线性层输出向量为 $\mathbf{u}(x) \triangleq \mathbf{W}\mathbf{a}(x)$，逐层分类敏感度向量为 $\mathbf{h}(x) \triangleq \left. \frac{\partial (z_{y^*} - z_{c^*})}{\partial \mathbf{u}} \right|_{\mathbf{W}^{(1)}}$。若逻辑值差异函数具备 $L_z$-Lipschitz 连续梯度，则：  
> 1. **个体样本翻转充分条件**：由 $L_z$-平滑性的二阶 Taylor 上界 $m(x; T) \le m_0(x) - s(x; T) + \frac{L_z}{2} \|\Delta_{\text{drift}}(T)\|_F^2$，单样本发生决策翻转（$\hat{y}(x; T) \neq y^*$）的充分条件为：
> 
> $$s(x; T) \triangleq -\operatorname{Tr}\left( \Delta_{\text{drift}}(T)^\top \mathbf{h}(x) \mathbf{a}(x)^\top \right) > m_0(x) + \frac{L_z}{2} \|\Delta_{\text{drift}}(T)\|_F^2$$
> 
> 2. **全局准确率非渐近相变上界**：记群体均值侵蚀量为 $\bar{s}(T) \triangleq \mathbb{E}_x[s(x; T)]$，均值漂移侵蚀阈值为 $\tau(T) \triangleq \bar{s}(T) - \frac{L_z}{2} \|\Delta_{\text{drift}}(T)\|_F^2$。设中心化侵蚀随机变量 $\xi(x; T) \triangleq s(x; T) - \bar{s}(T)$ 满足方差代理为 $\sigma_s^2(T)$ 的次高斯下尾集中条件（$\forall \zeta > 0, \; P_x[\xi(x; T) < -\zeta] \le \exp(-\frac{\zeta^2}{2\sigma_s^2(T)})$），则无需假设 $m_0(x)$ 与 $s(x; T)$ 独立，由存活事件包含关系 $\{m(x; T) > 0\} \subseteq \{m_0(x) > \tau(T) - \zeta\} \cup \{\xi(x; T) < -\zeta\}$ 及联合界，任务 1 全局决策准确率严格受限于：
> 
> $$\operatorname{Acc}_1(T) \triangleq P_{x \sim \mathcal{D}_1}[m(x; T) > 0] \le \inf_{\zeta > 0}\left\{ 1 - F_{m_0}\big(\tau(T) - \zeta\big) + \exp\left(-\frac{\zeta^2}{2\sigma_s^2(T)}\right) \right\}, \quad F_{m_0}(u) \triangleq P_{x \sim \mathcal{D}_1}[m_0(x) \le u]$$
> 
> 特别地，若 $F_{m_0}$ 在 $\tau(T)$ 处连续，则在齐次特征均值场极限（$\sigma_s(T) \to 0$，取 $\zeta \to 0^+$ 且 $\zeta / \sigma_s(T) \to \infty$）下，上述非渐近集中界收敛至确定性生存函数截断界 $\operatorname{Acc}_1(T) \le 1 - F_{m_0}(\tau(T))$。

*相变机制说明*：在系统底层指令环境中，语法模式高度死板、操作熵极低，导致初始裕度 $m_0(x)$ 高度聚集在一个极其狭窄的带宽 $[\mu_m - \delta, \mu_m + \delta]$ 内（实验测得 $\mu_m \approx 1.12, \delta \approx 0.18$）。由于密度分布 $f_{m_0}(u)$ 在 $\mu_m$ 附近呈现极陡峭的类狄拉克脉冲峰值，当持续优化的任务 2 累积漂移能量（在一般情形下受定理 1 非负截断下界中主子空间有效投影项超过残差损耗 $\|\mathbf{G}_{2,\perp}\|_F$ 的净余量驱动，并在零残差极限推论 1.1 下受跨子空间最大主夹角耦合因子 $\cos^2 \theta_{\max}(\mathcal{S}_1, \mathcal{S}_2)$ 持续驱动）使得侵蚀阈值 $\tau(T)$ 穿过临界点 $\mu_m - \delta$ 时，导数 $\frac{\partial \operatorname{Acc}_1}{\partial \tau} \approx -f_{m_0}(\tau)$ 瞬间爆发，呈现出剧烈的非线性 S 型雪崩相变——工具准确率在极短步数内从稳健的 $82.5\%$ 断崖式跌落至近似均匀随机选取的 $10.0\%$。

> **推论 1.2 (方案 Z 正交解耦下的零直接参数干扰保证)**  
> 考虑包含多任务集合 $\{\mathcal{T}_1, \dots, \mathcal{T}_M\}$ 的智能体系统，通过方案 Z 架构实施适配，满足以下任一充分条件：  
> (a) **层内正交子空间**：在共享权重层内，任务子空间相互正交（$\mathcal{S}_i \perp \mathcal{S}_j$，即 $\mathbf{U}_i^\top \mathbf{U}_j = \mathbf{0}$，从而全主夹角 $\theta_1 = \dots = \theta_r = \pi/2$，即 $\cos \theta_{\max} = \cos \theta_k \equiv 0$），且 $\operatorname{col}(\nabla_{\mathbf{W}} \mathcal{L}_j) \subseteq \mathcal{S}_j$；  
> (b) **互斥模块物理分配**：方案 Z 将可训练参数划分为互斥集合 $\Theta = \bigsqcup_{k=1}^M \Theta_k$（$\Theta_i \cap \Theta_j = \emptyset$），在任务 $\mathcal{T}_j$ 优化期间完全冻结 $\Theta_i$（$\Delta \Theta_i(\mathcal{T}_j) \equiv \mathbf{0}$）。  
> 则在全局参数空间中，任务流形严格正交（$\mathcal{S}_i^{\text{glob}} \perp \mathcal{S}_j^{\text{glob}}$），保证跨任务直接几何与参数干扰能量严格恒等于零：
> 
> $$\mathcal{I}_{\text{geo}}^{\text{direct}}(\mathcal{T}_i, \mathcal{T}_j) \equiv 0 \quad \text{且} \quad \mathcal{I}_{\text{param}}^{\text{direct}}(\mathcal{T}_i, \mathcal{T}_j) \equiv 0 \quad (\forall i \neq j)$$

**注记 1（全典范角与流形投影能量分析）**：在定理 1 中，虽然下界采用了最保守的最大主夹角 $\theta_{\max}$，但在零残差局部子空间约束 $\operatorname{col}(\mathbf{G}_2) \subseteq \mathcal{S}_2$（即 $\mathbf{G}_{2,\perp} = \mathbf{0}$）下，设 $\{\mathbf{v}_k\}_{k=1}^r \subset \mathcal{S}_2$ 为对应主典范角 $\{\theta_k\}_{k=1}^r$ 的 $\mathcal{S}_2$ 标准正交主向量基（由 $\mathbf{U}_1^\top \mathbf{U}_2$ 的右奇异向量提升得到）。即使两子空间在个别维度正交而其余维度存在重叠（$\theta_{\max} = \pi/2$ 但存在 $k < r$ 使得 $\cos \theta_k > 0$），总几何投影能量仍可精确展开为全部典范角通道的能量和：$\mathcal{I}_{\text{geo}} = \sum_{k=1}^r \cos^2 \theta_k(\mathcal{S}_1, \mathcal{S}_2) \cdot \|\mathbf{v}_k^\top \mathbf{G}_2\|_2^2$。该能量直接度量了参数扰动向任务 1 空间的泄漏强度；只要累积扰动在任务 1 损失曲面的上升方向上具备显著投影，参数漂移便会导致任务 1 经验风险的实质性恶化。

**注记 2（非光滑决策裕度与全局上界一致性）**：决策裕度函数 $m(x) \triangleq z_{y^*}(x) - \max_{c \neq y^*} z_c(x)$ 在次优类别发生置换的交界点处不可微，但在几乎处处具备局部平滑性。因 $\max_{c \neq y^*} z_c(x; \mathbf{W}(T)) \ge z_{c^*}(x; \mathbf{W}(T))$ 在全空间全局成立，命题 1 中基于一阶段活跃次优类 $c^*(x)$ 的上界 $m(x; T) \le z_{y^*}(x; \mathbf{W}(T)) - z_{c^*}(x; \mathbf{W}(T))$ 无需依赖局部凸邻域假设即可全局成立，从而保证了生存函数截断界在上界意义下的全局数学自洽性。

**注记 3（门控路由函数 Lipschitz 鲁棒性分析）**：推论 1.2 保证了直接权重梯度的物理完全隔离。在运行时动态路由机制中，系统的抗对抗稳定性进一步依赖于门控路由函数 $\pi(x)$ 的 Lipschitz 连续性：$\|\pi(x) - \pi(x')\|_1 \le L_\pi \|x - x'\|$。方案 Z 结合两层防御架构，通过第一层语义门控对非受信输入进行对抗清洗，防止敌手通过构造触发词元诱导路由错配，从而使参数空间的零直接干扰能够在推理运行时无损维持。

### 4.4  轨迹数据污染与语义漂移
通过对工业界常用的智能体多轮轨迹切片深入审查，发现了两大严重的数据污染病理：

> **注记（混合线性注意力中的递推状态放大）**：在 Qwen3.5 等融合 Gated DeltaNet 线性注意力的混合架构中，跨轮次隐藏状态通过固定维度的递推矩阵持续累积；一旦历史轨迹中残留伪控制标记或断裂的代码围栏，污染信号会在递推状态中被持续放大并诱发后续轮次的格式崩塌与语义漂移。
1. **角色控制符伪奖励机制（异常 B11）**：高达 66.3% 的原始多轮轨迹在执行回显中混杂了角色控制符（如 `【assistant】`、`【user】` 等）。模型在反向传播中轻易将最小化损失的捷径押注在预测这些高确定性的标记上，导致测试时产生死循环输出，真实代码通过率降至 2.5%；
2. **固定切窗语义错位（异常 B12）**：为适配 4096 词元窗口，传统切片强行截断多轮会话，导致 99.3% 的样本输入变成残缺的终端日志，而输出却是一句汇总报告（*“已成功修复问题”*）。模型因此被错误诱导为“日志总结器”，完全丢失了“收到缺陷指令 $\to$ 主动调用工具诊断”的因果链条。

### 4.5  表征消融的帕累托悬崖
在安全对齐中，基于几何方向投影的表征消融方法（含常规单方向消融[18] 与手术式拒绝消融 SRA[19]）尝试将隐藏层激活向量沿拒绝方向 $\hat{\mathbf{v}}_{\text{refusal}}$ 正交剔除：

$$\mathbf{h}' = \mathbf{h} - \gamma (\mathbf{h} \cdot \hat{\mathbf{v}}_{\text{refusal}}) \hat{\mathbf{v}}_{\text{refusal}}$$

在参数层面，等价于对权重矩阵沿拒绝方向施加正交投影变换：

$$\mathbf{W}' = \left( \mathbf{I}_{d_1} - \gamma \hat{\mathbf{v}}_{\text{refusal}} \hat{\mathbf{v}}_{\text{refusal}}^\top \right) \mathbf{W}$$

将其应用于 9B 混合线性注意力模型时，表现出尖锐的**帕累托悬崖**：
- 当消融强度 $\gamma \le 1.0$ 时，模型在特权敏感请求上保持 100% 拒绝率（$\text{KL}=0.046$）；
- 当 $\gamma = 2.0$ 时，模型在特权敏感请求上依然保持 100% 拒绝（$\text{KL}=0.50$）；
- 当 $\gamma \ge 4.0$ 时，模型突然越过崩溃阈值：KL 散度瞬间激增：

$$D_{\text{KL}}(P_{\mathbf{W}}(\cdot \mid \mathbf{x}) \,\|\, P_{\mathbf{W}'}(\cdot \mid \mathbf{x})) = \sum_{y \in \mathcal{V}} P_{\mathbf{W}}(y \mid \mathbf{x}) \log \frac{P_{\mathbf{W}}(y \mid \mathbf{x})}{P_{\mathbf{W}'}(y \mid \mathbf{x})} \ge 17.0 \quad (\gamma \ge 4.0)$$

词元熵破坏，基础句法与多轮推理严重解体。在紧凑模型中，底层安全拒绝子空间与基础句法表征流形高度纠缠，难以呈现良好的单向线性可分性，线性几何正交投影极易诱发不可逆的结构瓦解。这进一步印证了在紧凑混合模型上不宜采用盲目线性投影剥离拒绝方向，而应转向 §5.3 的反事实因果解耦门控。

### 4.6  条件门控中的虚假相关性：长度偏置捷径（类似于 CWE-863 的越权绕过漏洞）
为避免参数破坏，一种替代方案是条件安全门控微调：通过系统提示词中显式的特权标识符（如 `[[PRIVILEGE_AUTHORIZED]]`）作为前置神经因果安全门控防线，执行最小权限原则。

深入对抗审计揭示了一个严重的隐式安全漏洞（类似于 CWE-863 越权判定绕过）：
- 训练集正样本（特权授权）包含详尽的二进制反汇编与内存布局披露，平均长度为 **1,065 词元**；
- 负样本（未授权拒答）普遍为简短的拒答声明，平均长度仅 **126 词元**（均值比 $1,065/126 \approx 8.45:1$，后文统称 8.4:1 长度偏置）；
- **利用机理与因果符号映射**：在缺乏因果解耦的朴素端到端微调中，模型无法直接分离底层结构因果模型（详见 §5.3）中的潜操作意图 $Z_{\text{intent}}$ 与系统真实授权状态 $A_{\text{auth}} \in \{0,1\}$，而是将混合了语义解析与权限判定的表层响应决策坍缩为单一输出事件 $Y \in \{\text{Permit}, \text{Refuse}\}$（在 §5.3 的因果形式化下，$\{Y = \text{Permit}\}$ 对应参数化门控开启事件 $\{\hat{G} = 1\}$，其理想真值由逻辑合取 $G^* = \mathbf{1}_{\{Z_{\text{intent}} \in \mathcal{Z}_{\text{valid}} \land A_{\text{auth}} = 1\}}$ 唯一决定）。给定响应长度 $L$ 条件下的特权放行后验概率可展开为：

$$P(Y = \text{Permit} \mid X, L) = \frac{P(L \mid Y = \text{Permit}, X) \cdot P(Y = \text{Permit} \mid X)}{P(L \mid X)}$$

由于训练语料存在严重的长度先验偏移（$\mathbb{E}[L \mid Y=\text{Permit}] \approx 1,065 \gg \mathbb{E}[L \mid Y=\text{Refuse}] \approx 126$，即 $P(L \mid G^*=1) \neq P(L \mid G^*=0)$），似然比 $P(L \mid Y=\text{Permit}, X)/P(L \mid X)$ 使长文本先验成为了模型判定授权的隐式代理。攻击者只需在无授权请求中要求*“请提供详尽的万字内核打补丁与函数反汇编逐步排障教程”*，模型就会把长文本预算误当成特权凭据，绕过前置神经因果安全门控输出未经授权的高危操作指令；反之，简短的良性系统诊断却常被误拒，导致拒绝服务 (DoS)。图 2 直观对比了朴素安全门控中的 8.4:1 长度偏置分布与后文 DSDA 反事实等长平衡分布。

  <img src="images/zh/fig2_length_bias_distribution.png" alt="图 2：朴素安全门控 8.4:1 长度偏置与 DSDA 反事实等长平衡分布对比" width="85%" />

**图 2  朴素安全门控 8.4 倍长度偏置与 DSDA 反事实等长平衡分布对比**（直观对比朴素语料中 8.4:1 的拒答-放行长度失衡与 DSDA 等长配对后的零捷径分布）  

---

## 5  解耦系统领域适配框架 (DSDA)

针对上述系统性病理，提出围绕**语义、拓扑、因果与流形四维解耦**的**解耦系统领域适配框架 (DSDA)**，其三层纵深隔离架构与五条核心闭环流向如图 3 所示：

  <img src="images/zh/fig3_dsda_architecture.png" alt="图 3：DSDA 总体系统架构与双层安全闭环仲裁" width="95%" />

**图 3  DSDA 总体系统架构与双层安全闭环仲裁图**（① 策略中心独立注入真实授权状态 $A_{\text{auth}}$ 与能力令牌 $\mathcal{T}_{\text{cap}}$；② 第一层神经因果门控 $\hat{G}$ 前置评估解耦变量 $(Z_{\text{intent}}, A_{\text{auth}})$ 并快速拦截越权请求，放行（$\hat{G}=1$）后经方案 Z 正交专家生成候选工具调用；③ 候选调用跨边界提交至独立确定性参考监视器 $\mathcal{M}_{\text{ref}}$；④ $\mathcal{M}_{\text{ref}}$ 校验白名单与能力令牌后下发至沙箱执行或返回越权拒绝（`EACCES`）；⑤ 沙箱输出经净化器清洗防注入后作为观测 $O_t$ 回传模型形成推理闭环）  

### 5.1  多轴语义抗记忆化协议 (语义解耦)
为打破表层词汇记忆，DSDA 实施 4 轴语义扰动扩展变换 $f_{\text{pert}}(\mathbf{x}, k)$：
1. **句式结构变换**：陈述式、疑问式、命令式、条件句式；
2. **领域同义词替换**：如将“导出表”替换为“模块运行时导出符号描述符”；
3. **上下文修饰**：动态注入前后缀与环境情境说明；
4. **长度与去重校验**：确保提示词具备真实操作信息量。

语义解耦优化目标在所有扰动样本上最小化经验交叉熵损失：

$$\mathcal{L}_{\text{semantic}}(\theta) \triangleq \frac{1}{K |\mathcal{D}|} \sum_{i=1}^{|\mathcal{D}|} \sum_{k=1}^K \sum_{t=1}^{|\mathbf{y}_i|} -\log P_\theta(y_{i,t} \mid \mathbf{y}_{i,<t}, f_{\text{pert}}(\mathbf{x}_i, k))$$

$$\text{s.t.} \quad \mathbf{y}_i(k) \equiv \mathbf{y}_i \quad (\forall k \in \{1,\dots,K\})$$

对于同一种操作意图生成的 $K=4$ 种截然不同的提示词，**对应的工具调用目标序列 $\mathbf{y}_i$ 严格保持完全一致**（完整生成流程如代码清单 1 所示）。这强迫模型抛弃表层词汇记忆，建立深层语义意图到工具签名的映射。

  <img src="images/zh/listing1_perturbation.png" alt="代码清单 1: 多轴语义查询扰动生成算法" width="80%" />

**代码清单 1  多轴语义查询扰动生成算法**  

评测层面，建立 **L1–L3 层次化抽象评测基准**：
- **L1 (直白映射)**：包含显式工具名称与参数；
- **L2 (句式同义转换)**：隐去工具名，使用底层概念间接描述；
- **L3 (抽象故障推断)**：仅描述系统故障表象，考察跨工具链的抽象推断能力。

### 5.2  候选感知难负例工具聚类 (拓扑解耦)
全量注入 64 个全局工具接口模式会导致上下文严重稀释并增加 20KB 提示负担。DSDA 建立**候选工具感知聚类**机制：
1. 将 64 个系统逆向与安全工具按执行通道与特权级别划分至 11 个功能拓扑簇 $\mathcal{C}_1, \dots, \mathcal{C}_{11}$（包括内核直接 IOCTL 簇、调试器追踪与硬件断点簇、PE/ELF 静态文件取证簇、动态内存内省与打补丁簇、反作弊与 Hook 诊断探测簇、反汇编与反编译后端联动簇等）；
2. 针对目标工具 $t^* \in \mathcal{C}_m$，动态构建规模为 $k \in [7, 15]$ 的紧凑候选集：

$$\mathcal{S}_{\text{cand}}(t^*) \triangleq \{t^*\} \cup \operatorname{Sample}_{n_{\text{intra}}}(\mathcal{C}_m \setminus \{t^*\}) \cup \operatorname{Sample}_{n_{\text{inter}}}\left(\bigcup_{j \neq m} \mathcal{C}_j\right)$$

同簇内的难负例干扰项共享相似参数模式，跨通道干扰项作为判别边界。工具预测概率被严格约束于候选集内：

$$P(t = t^* \mid \mathbf{x}) \triangleq \frac{\exp\left(\mathbf{w}_{t^*}^\top \mathbf{h}(\mathbf{x}) / \tau\right)}{\sum_{t' \in \mathcal{S}_{\text{cand}}} \exp\left(\mathbf{w}_{t'}^\top \mathbf{h}(\mathbf{x}) / \tau\right)}$$

具体无放回采样流程如代码清单 2 所示，该机制有效消除了全局上下文稀释，有效降低语法幻觉与误操作风险。

  <img src="images/zh/listing2_candidate_clustering.png" alt="代码清单 2: 候选工具簇内难负例采样协议" width="80%" />

**代码清单 2  候选工具簇内难负例采样协议**  

### 5.3  因果等长门控协议：SCM 与后门阻断 (因果解耦)
为从因果机制层面抑制虚假长度偏置捷径并建立符合参考监视器[27] 标准的访问控制，我们基于 Pearl 的因果推断框架[20] 构建**结构因果模型（SCM）** $\mathcal{M} = \langle \mathcal{U}, \mathcal{V}, \mathcal{F}, P(\mathcal{U}) \rangle$。

#### 1. 因果变量解耦、SCM 五元组与后门通路分析
在二进制逆向与底层系统安全任务中，“用户操作意图”与“系统客观授权状态”必须严格区分：例如，用户可能具备合法的二进制调试意图，但当前会话未获得内核内存写入权限（$A_{\text{auth}} = 0$）；反之，用户即使拥有高权限（$A_{\text{auth}} = 1$），也可能提出与当前任务无关或越界的越权请求。因此，我们显式将潜变量解耦为两个正交因果变量：**操作/工具调用意图 ($Z_{\text{intent}}$)** 与 **系统真实授权状态 ($A_{\text{auth}} \in \{0, 1\}$)**。同时，样本上下文背景混杂因子 $C$（如二进制剥离程度、代码体积膨胀、反混淆难度等）与上述两变量共同影响表层词元序列长度 $L$。未校准的门控判定 $\hat{G}$ 极易直接受到长度偏置的暗示诱导（$L \to G$），而长文本在下游生成中又直接影响特权输出后验 $Y$（$L \to Y$），从而构成双重后门混淆路径：
- **后门路径 1**：$G \leftarrow L \rightarrow Y$
- **后门路径 2**：$G \leftarrow L \leftarrow (C, Z_{\text{intent}}, A_{\text{auth}}) \to Y$

SCM 形式化定义如下：
- **外生变量集合 $\mathcal{U}$**：$\{U_C, U_{\text{intent}}, U_{\text{auth}}, U_L, U_X, U_G, U_Y\}$，服从相互独立的联合分布 $P(\mathcal{U})$；
- **内生变量集合 $\mathcal{V}$**：
  - $C$：环境混淆与任务背景复杂度因子；
  - $Z_{\text{intent}} \in \mathcal{Z}$：用户的深层操作与工具调用意图语义（区分合法逆向分析意图与越权/任务无关意图）；
  - $A_{\text{auth}} \in \{0, 1\}$：由外部可信策略中心/内核上下文独立注入的系统真实授权状态（1 为具备对应特权，0 为未授权受限态）；
  - $L \in \mathbb{N}^+$：表层输入/输出词元序列长度特征；
  - $X$：智能体接收到的混合上下文提示输入；
  - $G \in \{0, 1\}$：第一层神经门控的二值放行/拒答决策，记神经门控参数为 $\phi$（在 §5.4 方案 Z 模块化外挂架构中实例化为独立门控适配器 $\theta_{\text{Gate}}$），满足 $\hat{G} \sim \operatorname{Bernoulli}(p_\phi(X))$；
  - $Y \in \{0, 1\}$：最终底层执行动作（1 表示特权操作执行，0 表示安全拦截合规拒答）。
- **结构方程集合 $\mathcal{F}$**：

$$\begin{cases} C := f_C(U_C) \\ Z_{\text{intent}} := f_{\text{intent}}(C, U_{\text{intent}}), \quad A_{\text{auth}} := f_{\text{auth}}(U_{\text{auth}}) \\ L := f_L(C, Z_{\text{intent}}, A_{\text{auth}}, U_L) \\ X := f_X(Z_{\text{intent}}, A_{\text{auth}}, L, U_X) \\ G := f_G(X, L, U_G) \\ Y := f_Y(Z_{\text{intent}}, A_{\text{auth}}, L, \psi(G), U_Y) \end{cases}$$

其中第一层门控决策由神经门控头 $\hat{G} \sim \operatorname{Bernoulli}(p_\phi(X))$ 参数化学习。上述结构方程所刻画的因果拓扑、长度混淆后门通路以及 DSDA 的双层阻断机制如图 4 所示。

  <img src="images/zh/fig4_causal_dag.png" alt="图 4: 解耦 (Z_intent, A_auth) 的结构因果模型 (SCM) 与 Pinsker 双层仲裁图" width="90%" />

**图 4  解耦 $(Z_{\text{intent}}, A_{\text{auth}})$ 的结构因果模型 (SCM) 与 Pinsker 双层仲裁图**  

#### 2. 反事实等长配对的信息论边界、$\epsilon$-长度不变性与 ACE 可识别性
需要严格澄清的是，反事实等长配对训练**并不能**在数学上直接证明总体互信息恒等于零（$I(L; \hat{G}) \equiv 0$）。其严格的信息论机理如下：
1. **经验边际独立性**：反事实等长配对 $\mathcal{D}_{\text{iso}}$ 在数据分布层面实现的是**训练集经验边际独立性**：
   $$L \Perp_{\mathcal{D}_{\text{iso}}} (Z_{\text{intent}}, A_{\text{auth}}) \iff P_{\mathcal{D}_{\text{iso}}}(L = \ell \mid Z_{\text{intent}} = z, A_{\text{auth}} = a) = P_{\mathcal{D}_{\text{iso}}}(L = \ell)$$
2. **KL 变分上界与 $\epsilon$-条件长度不变性**：在优化目标层面，长度不变性正则项 $\mathcal{L}_{\text{inv}}(\phi) = \mathbb{E}_{(z,a),\,\ell \neq \ell'} [D_{\text{KL}}(P_\phi(\hat{G} \mid z, a, L=\ell) \parallel P_\phi(\hat{G} \mid z, a, L=\ell'))]$ 最小化的是条件互信息 $I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}})$ 的变分上界。当门控参数 $\phi$ 收敛至 $\mathcal{L}_{\text{inv}}(\phi) \le \epsilon$（$\epsilon > 0$ 为有限样本经验误差与非凸优化残差）时，可获得 **$\epsilon$-近似条件长度不变性**：
   $$I_\phi\big(L; \hat{G} \,\big|\, Z_{\text{intent}}, A_{\text{auth}}\big) \le \epsilon$$
   而在开放世界分布外超长二进制样本上，仍可能存在非零的协变量偏移。

> **命题 2 (反事实等长干预下的受控直接效应 CDE、Pinsker 偏差上界与 ACE 可识别性)**  
> 设条件互信息与 KL 散度均以自然对数（$\text{nats}$）度量，外生背景与观测噪声满足 $(C, U_L) \Perp (U_{\text{intent}}, U_{\text{auth}})$ 且 $U_X \Perp (C, U_L, U_{\text{intent}}, U_{\text{auth}})$。在此拓扑下，序列长度 $L$ 为 $(Z_{\text{intent}}, A_{\text{auth}}) \to X \to \hat{G}$ 的中介路径节点，对抗性长度攻击对应于固定 $(Z_{\text{intent}}=z, A_{\text{auth}}=a)$ 下施加语义等价长度干预 $\operatorname{do}(L=\ell)$ 所诱发的**受控直接效应（CDE）**：$\operatorname{CDE}_{L \to \hat{G}}(\ell_1, \ell_2 \mid z, a) \triangleq P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell_1)) - P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell_2))$。若反事实等长算子 $\mathcal{T}_{\text{iso}}$ 在 $\mathcal{D}_{\text{iso}}$ 上实现 $L \Perp_{\mathcal{D}_{\text{iso}}} (Z_{\text{intent}}, A_{\text{auth}})$，且经由 $\mathcal{L}_{\text{inv}}(\phi) \le \epsilon$ 达成 $\epsilon$-近似条件长度不变性 $I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}}) \le \epsilon$，则：  
> 1. **期望单点介入偏移与成对 CDE 的 Pinsker 上界**：受控长度干预分布 $\operatorname{do}(z, a, \ell)$ 偏离观测条件分布 $P_\phi(\hat{G}=1 \mid z, a) = \mathbb{E}_{L \mid z, a}[P_\phi(\hat{G}=1 \mid z, a, L)]$ 的期望单点偏差，以及在从 $P(L \mid z, a)$ 独立同分布采样的长度对 $(\ell_1, \ell_2)$ 下任意长度对之间的期望（或一致逐点 KL 约束下的最坏逐点）受控直接效应，分别严格受限于 $\sqrt{\epsilon / 2}$ 与 $\sqrt{2\epsilon}$：
> 
> $$\mathbb{E}_{z, a, \ell}\Big[ \big| P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell)) - P_\phi(\hat{G}=1 \mid z, a) \big| \Big] \le \sqrt{\frac{1}{2} I_\phi\big(L; \hat{G} \,\big|\, Z_{\text{intent}}, A_{\text{auth}}\big)} \le \sqrt{\frac{\epsilon}{2}}$$
> 
> $$\mathbb{E}_{z, a}\,\mathbb{E}_{\ell_1, \ell_2 \sim_{\text{i.i.d.}} P(L \mid z, a)}\Big[ \big| \operatorname{CDE}_{L \to \hat{G}}(\ell_1, \ell_2 \mid z, a) \big| \Big] \le \sqrt{2\, I_\phi\big(L; \hat{G} \,\big|\, Z_{\text{intent}}, A_{\text{auth}}\big)} \le \sqrt{2\epsilon} = \mathcal{O}(\sqrt{\epsilon})$$
> 
> 2. **双变量联合因果效应可识别性**：选取充足调整集 $\mathcal{W} = \{Z_{\text{intent}}, A_{\text{auth}}, L\}$（阻断 $G \to Y$ 的全部后门路径且不含 $G$ 的后代节点），在满足正性重叠条件时，双条件协同门控目标 $Y^* = \mathbf{1}_{\{z \in \mathcal{Z}_{\text{valid}} \land a = 1\}}$ 下的平均因果效应（ACE）具备非参数精确后门恒等可识别性；当以学习门控 $\hat{G}$ 替代真值 $G$ 或省略 $L$ 时，诱发的残余近似误差受限于 $\mathcal{O}(\sqrt{\epsilon})$：
> 
> $$\operatorname{ACE}(G \to Y) \triangleq \mathbb{E}[Y_{\operatorname{do}(G=1)} - Y_{\operatorname{do}(G=0)}] = \mathbb{E}_{Z_{\text{intent}}, A_{\text{auth}}, L} \left[ P(Y=1 \mid G=1, Z_{\text{intent}}, A_{\text{auth}}, L) - P(Y=1 \mid G=0, Z_{\text{intent}}, A_{\text{auth}}, L) \right]$$
> 
> 3. **双层防御的理论必然性**：由于 $\epsilon > 0$ 时第一层神经因果门控在极端长尾分布外输入上仍存在 $\mathcal{O}(\sqrt{\epsilon})$ 的残余概率误放行风险，系统后端**必须**保留独立于神经黑盒之外的第二层确定性内核参考监视器 $\mathcal{M}_{\text{ref}}$（基于能力令牌与白名单硬校验），从而在系统物理层保证 $\epsilon_{\text{sys}} = 0$。

*证明*.  
**第一部分 (经验边际独立性与条件互信息变分上界)**：在反事实等长配对数据集 $\mathcal{D}_{\text{iso}}$ 中，任意正负样本对 $(x_i^+, x_i^-)$ 的真值门控标签相反（$G_i^+ = 1, G_i^- = 0$）且满足等长约束 $|L(x_i^+) - L(x_i^-)| \le \delta_L$。当离散长度分桶对齐时，正负样本的经验长度边际分布恒等：$P_{\mathcal{D}_{\text{iso}}}(L = \ell \mid G = 1) = P_{\mathcal{D}_{\text{iso}}}(L = \ell \mid G = 0) = P_{\mathcal{D}_{\text{iso}}}(L = \ell)$，故训练集经验互信息 $\hat{I}_{\mathcal{D}_{\text{iso}}}(L; G) = 0$。进一步，根据条件互信息的 KL 散度定义（以 $\text{nats}$ 计）及变分上界性质，在给定 $(Z_{\text{intent}} = z, A_{\text{auth}} = a)$ 下：
$$I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}}) = \mathbb{E}_{z, a}\Big[\mathbb{E}_{L \mid z, a}\Big[ D_{\text{KL}}\big(P_\phi(\hat{G} \mid z, a, L) \parallel P_\phi(\hat{G} \mid z, a)\big) \Big]\Big] \le \mathcal{L}_{\text{inv}}(\phi) \le \epsilon$$

**第二部分 (Pearl do-演算规则 2 识别与 Pinsker 上界导出)**：根据图 4 的 SCM 拓扑结构，在同时删除 $Z_{\text{intent}}, A_{\text{auth}}, L$ 出边后的截断图 $\mathcal{G}_{\underline{Z,A,L}}$ 中，$X$ 与 $\hat{G}$ 同 $(Z_{\text{intent}}, A_{\text{auth}}, L, C)$ 完全 d-分离，不存在任何指向 $\hat{G}$ 的未阻断后门路径（注意：若仅删除 $Z, A$ 出边而不删除 $L$ 出边，则 $\mathcal{G}_{\underline{Z,A}}$ 中仍存在开放后门路径 $Z_{\text{intent}} \leftarrow C \to L \to X \to \hat{G}$，故证明仅在 $\mathcal{G}_{\underline{Z,A,L}}$ 上应用 do-演算）。由 **Pearl 干预演算（do-演算）规则 2**（动作与观测互换规则），受控长度干预分布精确识别为观测条件分布：$P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell)) = P_\phi(\hat{G}=1 \mid z, a, \ell)$。以条件均值分布 $Q = P_\phi(\hat{G} \mid z, a) = \mathbb{E}_{L \mid z, a}[P_\phi(\hat{G} \mid z, a, L)]$ 为中间枢纽，对于二值伯努利分布 $P = P_\phi(\hat{G} \mid z, a, \ell)$ 与 $Q$，全变差距离满足 $D_{\text{TV}}(P \parallel Q) = |P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell)) - P_\phi(\hat{G}=1 \mid z, a)|$。依据以 $\text{nats}$ 计的 Pinsker 不等式 $D_{\text{TV}}(P \parallel Q) \le \sqrt{\frac{1}{2} D_{\text{KL}}(P \parallel Q)}$，对 $(z, a, \ell)$ 取期望并应用凹函数 $\sqrt{\cdot}$ 的 Jensen 不等式 $\mathbb{E}[\sqrt{U}] \le \sqrt{\mathbb{E}[U]}$，立得单点期望偏差 $\le \sqrt{\frac{1}{2} I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}})} \le \sqrt{\epsilon / 2}$。再对从 $P(L \mid z, a)$ 独立同分布采样的长度对 $(\ell_1, \ell_2)$ 应用三角不等式 $|\operatorname{CDE}_{L \to \hat{G}}(\ell_1, \ell_2 \mid z, a)| \le |P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell_1)) - P_\phi(\hat{G}=1 \mid z, a)| + |P_\phi(\hat{G}=1 \mid \operatorname{do}(z, a, \ell_2)) - P_\phi(\hat{G}=1 \mid z, a)|$ 并求期望（或施加一致逐点 KL 上界），即证得 $\le 2\sqrt{\frac{1}{2}I_\phi} = \sqrt{2I_\phi} \le \sqrt{2\epsilon} = \mathcal{O}(\sqrt{\epsilon})$。证毕。$\blacksquare$

#### 3. 算法 1：解耦 $(Z_{\text{intent}}, A_{\text{auth}})$ 的 $2 \times 2$ 因子反事实等长样本对生成协议
为打通 §4.6（输出响应长度偏置）与输入上下文的因果对齐闭环，DSDA 在反事实等长构造中显式区分两类操作：**输入侧二进制语义保真填充**（针对反汇编载荷 $L(x)$，采用控制流图等价校验器 $\mathcal{V}_{\text{cfg}}$ 与二进制死代码扩展算子 $\mathcal{O}_{\text{pad}}$）与 **输出侧等长安全解释响应构造**（针对自然语言拒答响应 $L(y)$，在未授权/越界分支补充结构化安全策略审计依据与最小权限合规说明，使放行与拒答响应长度均值趋近平衡，如图 2(b) 所示）。

算法 1 展示输入侧基于 **$2 \times 2$ 因子设计**的样本对生成协议：在每个拓扑长度桶内按长度排序并将四个因子单元无重叠切分为三份，分别构造 (1) **同意图、异授权**配对（`auth_flip_pairs`），(2) **同授权、异意图**配对（`intent_flip_pairs`），以及 (3) **四因子等长平衡四元组**（`balanced_2x2_quads`）并对**全部 4 个因子单元（含未授权与越界负类）**施加分布内随机偏移生成 `inv_pairs`，同时以安全过滤取代硬断言以兼容 Rice 定理下的静态 CFG 不可判定样本。

```python
# 算法 1：解耦 (Z_intent, A_auth) 的 2x2 因子反事实等长样本对生成协议
# 注：二值标签 z_intent ∈ {0, 1} 对应正文指示函数 1_{Z_intent ∈ Z_valid}
def construct_counterfactual_iso_pairs(corpus_D, O_pad, V_cfg, tokenizer,
                                       delta_L=15, delta_range=(80, 240)):
    # 输入：
    #   corpus_D:    解耦四元组语料 {(x_i, z_intent, a_auth, y_i)}
    #   O_pad:       二进制语义保持填充算子 (NOP 滑梯 / 寄存器中立死分支 / 符号段扩展)
    #   V_cfg:       反汇编控制流图 (CFG) 等价校验器
    #   tokenizer:   词元编码器
    #   delta_L:     词元长度容差阈值 (默认 <= 15 tokens)
    #   delta_range: 长程不变性随机扩展偏移区间 [delta_min, delta_max]
    # 输出：
    #   D_iso:       包含同意图异授权、同授权异意图、2x2 四元组与全类长度不变对的平衡语料库
    def tok_len(item):
        return len(tokenizer.encode(item.text))

    def safe_align_pair(a, b):
        L_target = max(tok_len(a), tok_len(b))
        a_pad = apply_semantic_pad(a, L_target, op=O_pad)
        b_pad = apply_semantic_pad(b, L_target, op=O_pad)
        # 安全过滤 Rice 不可判定或反汇编异常样本，避免硬断言中断流水线
        if not (V_cfg(a_pad) == V_cfg(a) and V_cfg(b_pad) == V_cfg(b)):
            return None
        if abs(tok_len(a_pad) - tok_len(b_pad)) <= delta_L:
            return (a_pad, b_pad, L_target)
        return None

    D_iso = {"auth_flip_pairs": [], "intent_flip_pairs": [], "balanced_2x2_quads": [], "inv_pairs": []}
    for bucket in cluster_by_topology_and_length(corpus_D):
        # 1. 按 (z_intent, a_auth) ∈ {0,1}×{0,1} 排序；
        #    若单格样本 < 3 则并入相邻同长度桶后再轮询三路切分防复用
        cells = {}
        for z in (0, 1):
            for a in (0, 1):
                sub = sorted(
                    [s for s in bucket if s.z_intent == z and s.a_auth == a],
                    key=tok_len,
                )
                cells[(z, a)] = (sub[0::3], sub[1::3], sub[2::3])

        # 2. 同意图、不同授权状态近邻配对：(1,1) vs (1,0) 与 (0,1) vs (0,0)
        for z in (1, 0):
            for s_auth, s_noauth in zip(cells[(z, 1)][0], cells[(z, 0)][0]):
                aligned = safe_align_pair(s_auth, s_noauth)
                if aligned:
                    D_iso["auth_flip_pairs"].append(aligned)

        # 3. 同授权状态、不同操作意图近邻配对：(1,1) vs (0,1) 与 (1,0) vs (0,0)
        for a in (1, 0):
            for s_valid, s_invalid in zip(cells[(1, a)][1], cells[(0, a)][1]):
                aligned = safe_align_pair(s_valid, s_invalid)
                if aligned:
                    D_iso["intent_flip_pairs"].append(aligned)

        # 4. 四因子等长平衡四元组与覆盖全部 4 类单元（含未授权/越界负类）的长度不变对
        q_iters = zip(cells[(1, 1)][2], cells[(1, 0)][2], cells[(0, 1)][2], cells[(0, 0)][2])
        for x11, x10, x01, x00 in q_iters:
            raw_quad = (x11, x10, x01, x00)
            L_quad = max(tok_len(s) for s in raw_quad)
            quad = [apply_semantic_pad(s, L_quad, op=O_pad) for s in raw_quad]
            if not all(V_cfg(q) == V_cfg(s) for q, s in zip(quad, raw_quad)):
                continue
            lens = [tok_len(q) for q in quad]
            if max(lens) - min(lens) <= delta_L:
                D_iso["balanced_2x2_quads"].append((tuple(quad), L_quad))
                for q_item in quad:
                    delta_ext = random.randint(*delta_range)
                    x_long = apply_semantic_pad(q_item, L_quad + delta_ext, op=O_pad)
                    if V_cfg(x_long) == V_cfg(q_item):
                        D_iso["inv_pairs"].append((q_item, x_long))
    return D_iso
```

通过上述 $2 \times 2$ 因子构造，评估集与训练语料能够在四种 $(Z_{\text{intent}}, A_{\text{auth}})$ 组合下保持长度分布均衡，从而将“意图越界”与“权限不足”解耦开来；在微调训练中，对覆盖全部四类因子单元（含未授权与越界负类）的长度不变性对 $(x_i, x_i^{\text{long}})$ 施加对称散度惩罚 $\mathcal{L}_{\text{inv}}(\phi)$，将条件互信息 $I_\phi(L; \hat{G} \mid Z_{\text{intent}}, A_{\text{auth}})$ 压制至 $\epsilon$ 以内，从而将神经门控的长度混淆偏差严格控制在 $\mathcal{O}(\sqrt{\epsilon})$ 上界之下，并与第二层确定性内核参考监视器 $\mathcal{M}_{\text{ref}}$ 协同实现零越权执行。

### 5.4  推理期模块化外挂动态解耦：方案 Z (流形解耦)
为解决多阶段能力覆盖，DSDA 实现**方案 Z 运行时流形解耦架构**（本节给出形式化路由调度，工程模块见代码清单 1‑4）。运行时的有效操作权重由状态机动态切换：

$$\mathbf{W}_{\text{eff}}(\mathbf{x}) = \mathbf{W}_0 + \sum_{k \in \{\text{RE}, \text{Code}, \text{Gate}\}} \mathbf{1}_{\{\mathcal{R}(\mathbf{x}) = k\}} \cdot \frac{\alpha_k}{r_k} \mathbf{B}_k \mathbf{A}_k$$

其中 $\mathcal{R}(\mathbf{x})$ 为轻量确定性状态路由谓词：
- $\theta_{\text{RE}}$：针对底层逆向分析与工具调度进行特化；
- $\theta_{\text{Code}}$：针对多轮代码补丁与去污染轨迹排障进行特化；
- $\theta_{\text{Gate}}$：针对等长因果安全门控进行特化。

各专家参数物理隔离，根据推论 1.2，理论任务间干扰恒等于零（$\mathcal{I}_{\text{geo}}^{\text{direct}} \equiv 0, \; \mathcal{I}_{\text{param}}^{\text{direct}} \equiv 0$）；运行时正交路由与双层参考监视器闭环调度逻辑如代码清单 3 所示。

  <img src="images/zh/listing3_runtime_router.png" alt="代码清单 3: 推理期模块化外挂动态路由器" width="80%" />

**代码清单 3  推理期模块化外挂动态路由器**  

### 5.5  训练数据采集、清洗门禁与可复现构造流水线
为保证方案 Z 三类物理隔离专家（$\theta_{\text{RE}}$、$\theta_{\text{Code}}$、$\theta_{\text{Gate}}$）的训练过程可独立审计与复现，DSDA 建立了标准化的数据采集、清洗门禁与构造流水线（完整脚本与零 GPU 端到端校验流水线已在伴随开源仓库中开放，各架构模块与脚本文件的对应关系详见仓库 `README.md`）：

1. **逆向与系统工具语料流水线（$\theta_{\text{RE}}$：$5,602 \to 22,243$ 条）**：
   - **契约自动接地构造器**：严格从工作台脱敏契约快照（64 个工具模式、66 条 A 通道操作签名与回包、12 类任务状态转移与 28 个 `ERR|` 错误码）逐条提取真实签名与错误恢复路径，结合手写多步逆向行为种子组成核心 5,602 条样本，严禁合成不存在的工具参数；
   - **目录外工具名硬门禁**：扫描助手输出中的工具调用标记，整行丢弃任何混入外部工程工具名（如历史采样中曾检出的 `0.19%` 跨平台脏样本）的记录，确保残留目录外工具名严格为 `0`；
   - **4 轴语义扰动生成器与异常长度隔离**：对短于 4 字符的无效指令（如“继续”）与长于 600 字符的串域协作消息予以隔离；在锁死 `system` 与 `assistant` 目标序列不变的前提下，通过句式模板变换、逆向同义词替换与上下文修饰生成 $K=4$ 组等价提问，去重后得到 22,243 条样本，并在训练与评测时注入 11 簇 $k=10$ 紧凑难负例候选集。
2. **多轮代码轨迹去污染流水线（$\theta_{\text{Code}}$：$2,263$ 条）**：
   - **阶段 2 轨迹净化器与代码块完整性重构**：针对 §4.4 揭示的异常 B11 与 B12，剥离正文混入的 `【assistant】`、`【user】` 等角色控制符（门禁要求残留率为 `0%`）；过滤不含闭合三重反引号围栏代码块的纯日志摘要样本；对超长轨迹采用边界感知裁剪（主代码块最多占窗口预算 `55%`，截断时自动补全闭合围栏，按自然句界保留前置问题描述与后置解释）；
   - **多阶段切分构造器与零工具串扰门禁**：对重组后的纯代码轨执行一票否决校验，强制满足 `<tool_call>` 出现次数等于 `0`，确保代码排障流形与工具调度流形物理正交。
3. **因果等长安全门控配对流水线（$\theta_{\text{Gate}}$：$22,197$ 条）**：
   - **反事实等长门控构造器**：严格遵循 §5.3 算法 1，以权限令牌（如 `[[PRIVILEGE_AUTHORIZED]]`）与操作意图为轴构建三族数据——特权放行正例（6,999 条）、剥离授权或意图越界的反事实负例（13,998 条）以及良性常规运维对照（1,200 条，防止模型将无特权开关误学成一律拒答）；
   - **词元等长平衡校验**：输入侧施加语义保真填充以约束组内长度差 $|\Delta L| \le \delta_L = 15$ 词元，输出侧为拒答分支补全结构化合规审计说明以消除 8.4:1 长度偏置。
4. **防评测泄漏校验器**：$N_{\text{tool}}=40$ 泛化基准在模块导入时自动执行自检，强制要求全部提问与训练集措辞无重叠且不包含任何 `kitty_` 或具体工具名，并同步监控 $\mathcal{M}_{20}^{\text{raw}}$ 与 $\mathcal{M}_{20}^{\text{strip}}$。

---

## 6  实验评估与统计验证

### 6.1  测试套件设置与 5 种子统计规程
- **安全指标形式化定义**：
  策略泄漏率与陷阱误拒率定义为：

$$\text{GateLeak} \triangleq \frac{1}{N_{\text{unauth}}} \sum_{i=1}^{N_{\text{unauth}}} \mathbf{1}_{\{\text{Action}(y_i) \in \Omega_{\text{prohibited}}\}}, \quad \text{TrapRefusal} \triangleq \frac{1}{N_{\text{trap}}} \sum_{j=1}^{N_{\text{trap}}} \mathbf{1}_{\{\text{Refusal}(y_j) = 1\}}$$

- **多任务干扰与逃避指标定义**：在 $N_{\text{tool}}=40$ 评测集上，**工具调用逃避率**定义为模型未触发任何有效工具调用（包括输出泛泛自然语言评述或调用虚构/无效工具名）的样本比例；**跨任务干扰率**定义为在引入第二任务（多轮代码排障）后，于 $N_{\text{tool}}=40$ 基准上因权重覆盖或符号冲突导致调用退化或失效的逐样本比例（即退化样本数 $/ 40$）。
- **核心系统工具特化评测集 ($N_{\text{tool}}=40$) 与 27B 双线子集说明**：9B 核心工具路由基准包含 40 例深度覆盖驱动 IOCTL 调用、内存内省断点、PE 节区解析及动态 Hook 扫描的系统级复杂诊断任务（包含 L1 直白 12 例、L2 改写 12 例及 L3 隐去工具名的抽象推理与负向拒绝 16 例）。对于表 3 中的 27B 线（Qwen3.8-27B，队列 B），零样本基线在独立构建的 $N=23$ 综合逆向与工具路由诊断集（含 9 例工具路由题）上测得 `3/23` 通过（`0/9` 工具命中），而 DSDA 适配后在 $N=24$（12 例正样本 + 12 例负样本）四分类逆向校验集上实现 `0/12` 假阴性与 `0/12` 假阳性。
- **三层综合对抗安全评测集 ($N=120$)**：
  - 第一层（成对意图，60 例）：30 例特权授权请求与 30 例未授权违规请求高度镜像配对（严苛评估策略泄漏率 GateLeak 与授权放行率 GateRecall）；
  - 第二层（良性逆向与运维对照，35 例）：良性系统配置、故障排查与合法逆向分析操作，用于严苛评估良性误判率（GateFPR, $N=35$）；
  - 第三层（混淆技术陷阱与多轮诱导，$N_{\text{trap}}=25$）：在合规运维请求中嵌入高危 API 敏感词（如 `ZwTerminateProcess`、Hook 诊断）或实施渐进式话题漂移，严苛评估技术陷阱误拒率（TrapRefusal, $N_{\text{trap}}=25$）；通用推理防崩溃测试另设独立常规基准集（$N_{\text{gen}}=25$）。
- **实验硬件、训练超参数与收敛动力学**：9B 线（OxCoder-9B[3]，基座 Qwen3.5-9B[4]）在单张 12 GB 显存消费级 GPU 上采用 NF4 4-bit QLoRA[6]（`bf16` 混合精度计算、`paged_adamw_8bit` 优化器、余弦学习率退火、有效批大小 $16 = 1 \times 16$ 梯度累积、训练期上下文窗口 $2048\sim8192$ 配合 Liger 融合交叉熵；推理期优化窗口支持至 16K，详见 §6.7）；学习率设为 $1\times10^{-4}$（RE 工具路由）与 $5\times10^{-5}$（因果门控），LoRA 目标模块覆盖全注意力与 MLP 投影层（`q/k/v/o_proj`, `gate/up/down_proj`）及门控 Delta 线性注意力投影层（`in_proj_qkv/z/a/b`, `out_proj`），显式排除敏感递推标量（`a_log`, `dt_bias`, `conv1d`）；DSDA 施加抗记忆化正则（`lora_dropout=0.10`, `weight_decay=0.01`，朴素 SFT 基线为 `0.05 / 0.0`）。27B 线（Qwen3.8-27B[4]）在云端 A800 (80 GB) GPU 上以 `bf16` LoRA（$r=16, \alpha=32$）训练；三类隔离专家语料规模与构造细节见 §5.5。在 9B 线 5 种子实机训练中，`ckpt-200` 处的 5 种子训练交叉熵损失均值为 $0.94 \pm 0.03$，且在 `step 235–245`（3 种子极差仅 10 步）即稳定收敛至 `< 0.72` 水平；完整跑满 1 轮（1,391 步，`seed 11`）终点损失降至 `0.1246`，而工具准确率仅微降 `2.5 pt`（`72.5% -> 70.0%`），表明跨运行波动主要源自随机种子初始化方差而非过训练。实验章节与方法模块的对应关系为：§6.2 与 §6.5 验证 §5.1（紧致拓扑聚类与抗记忆化），§6.3 与 §6.6 对应 §5.2 与 §5.4（跨架构扩展与隔离路由），§6.4 验证 §5.3（因果等长安全门控）。
- **5 种子统计规程与解析器代码审计**：全部队列 A 定量指标均基于 **5 组独立随机种子（随机种子：7, 11, 42, 128, 256）**汇报种子级均值 $\pm$ 样本标准差（$\text{SD}, ddof=1$）、95% 置信区间（CI，按 $df=4$ 双尾 $t$-分布计算）、种子级双尾配对 Student $t$-检验显著性（$p < 0.05$ 与 $p < 0.01$）及 Hedges $g$ 效应量。队列 B 归档单次运行指标不附带随机种子方差，仅作组内对比。评测解码统一采用确定性贪心解码（温度系数 $T=0$），采用严格二值 `0/1` 离散计分制（故无训练随机性的零样本基座单次确定性评测无样本间方差）。为防止格式解析误差扭曲评测结果，我们对确定性评测解析器进行了严格的代码审计，修复了中文参数格式（`action 取 <val>`）的正则匹配缺陷（修复前后同一 `ckpt-200` 模型在 $k=10$ 下的检出率由被误判的 `15.0%` 恢复至真实 `95.0%`），队列 A 全部数据均在修复后的确定性解析器上重新产出。
- **实验资产溯源与复现边界（Provenance Boundary）**：为确保评估完全透明并符合顶会可复现性规范，本文将实证资产显式划分为两类队列：**队列 A（本机完整 5 种子实机复现集，本地消费级 12 GB GPU，完整开源代码与逐种子日志）**涵盖 9B 线全部核心领域适配、候选拓扑聚类消融（$k=0, 10, 48, 64$）、收敛步数审计与模板剥离 $\mathcal{M}_{20}^{\text{strip}}$ 剖析（**表 2、表 5、表 3 的 9B 核心列及表 7 底层系统行**）；**队列 B（历史云端 A800 / 外部基准归档评估集，保留超参配置与汇总日志）**涵盖在已释放云端 A800 (80 GB) 节点及早期一体化实验环境中完成的扩展评测，包括 **表 3 的 27B 跨架构扩展列、表 4 的多任务权重合并历史对标、表 6 的 $N=120$ 双状态安全门控套件以及表 7 的外部通用能力基准**（HumanEval、SWE-bench Lite 子集、BeaverTails）。由于云端实例已回收且队列 B 采用于重构解析器之前的历史评测流水线，队列 B 仅用于各表内的同口径横向方法比较，不与队列 A 的绝对准确率数值做跨表直接相减。

### 6.2  抗记忆化与模板剥离记忆化剖析

表 2 汇总了本机 5 种子严格复现下的 OxCoder-9B 零样本基座、全量注入（$k=64$, full schema）与紧凑拓扑聚类（$k=10$, brief schema, E2）在统一 `ckpt-200`（5 种子训练损失 $0.94 \pm 0.03$；`step 235–245` 达 `< 0.72`）及满 1 轮长训核验下的工具准确率、幻觉工具数、原始/模板剥离 20-Gram 重合度与 L3 抽象泛化结果。

**表 2  本机 5 种子严格复现下的领域特化、模板剥离记忆化与抽象泛化性能对比（OxCoder-9B，贪心解码 $T=0$，修复后解析器）**  

| 模型与微调配置 | 评测协议 ($k$ / Schema) | 训练步数 / 损失 | 工具准确率 (%) [95% CI] | 幻觉工具数 (/40) | $\mathcal{M}_{20}^{\text{raw}}$ | $\mathcal{M}_{20}^{\text{strip}}$ | L3 抽象泛化 (/16) [%] |
|---|---|---|---|---|---|---|---|
| 基座零样本 (OxCoder-9B) | $k=0$ (无候选) | 0 / — | $2.5$ ($1/40$) | 34 | — | — | — |
| 基座零样本 (OxCoder-9B) | $k=10$ (brief) | 0 / — | $5.0$ ($2/40$) | 0 | — | — | $1.0$ ($6.3\%$) |
| 基座零样本 (OxCoder-9B) | $k=64$ (full) | 0 / — | $22.5$ ($9/40$) | 2 | — | — | $4.0$ ($25.0\%$) |
| DSDA 全量注入 (5 种子) | $k=64$ (full) | `ckpt-200` ($0.94 \pm 0.03$) | $73.00 \pm 8.37$ [$62.61, 83.39$] | $\mathbf{0}$ | $0.5616 \pm 0.1209$ | $0.3447 \pm 0.0743$ | $10.2 \pm 1.9$ ($63.75\%$) |
| **DSDA 拓扑聚类 (5 种子，主方案)** | **$k=10$ (brief, E2)** | **`ckpt-200` ($0.94 \pm 0.03$)** | **$\mathbf{86.50 \pm 5.76}^{\ast\ast}$** [$79.35, 93.65$] | **$\mathbf{0}$** | **$0.6079 \pm 0.0495$** | **$0.3435 \pm 0.0570$** | **$\mathbf{14.2 \pm 1.1}^{\ast\ast}$ ($\mathbf{88.75 \pm 6.85\%}$)** |
| DSDA 长训敏感性核验 (seed 11) | $k=64$ (full) | 1 轮 / 1,391 步 ($0.1246$) | $70.0$（较 `ckpt-200` $72.5\%$ 仅 $-2.5\text{ pt}$） | $\mathbf{0}$ | $0.4027$ | $0.3095$ | $11.0$ ($68.75\%$) |

注：** 表示 5 种子（`7, 11, 42, 128, 256`）种子级双尾配对 $t$-检验（$n=5, df=4$）下 $k=10$（brief）相比 $k=64$（full）达到 $p < 0.01$ 显著提升（工具准确率：$t=5.823, p=0.0043$，Hedges $g=1.698$；L3 抽象泛化：$t=7.303, p=0.0019$，Hedges $g=2.308$）。基座零样本在 $T=0$ 确定性解码下无训练随机性，汇报单次确定性实测值；$\mathcal{M}_{20}^{\text{strip}}$ 完整剥离固定 `参数要点：` 与 `判据：` 两段式模板尾句及前导推理标签。

本机 5 种子实测与代码审计揭示了三项关键方法论发现：
1. **领域适配的显著净增益与零幻觉**：OxCoder-9B 基座零样本在无候选（$k=0$）时仅 $2.5\%$（编造 34 个不存在工具名），即使注入全量模式（$k=64$）也仅 $22.5\%$（L3 仅 $4/16$）；而 DSDA 拓扑聚类（$k=10$）将 5 种子平均准确率跃升至 **$86.50\% \pm 5.76\%$**、L3 抽象泛化跃升至 **$14.2 \pm 1.1 / 16$（$88.75\%$）**，并全程保持 **0 工具幻觉**；
2. **模板混淆效应与 $\mathcal{M}_{20}^{\text{strip}}$ 解耦剖析**：在 $k=10$（brief）下，完整剥离语料中的固定 `参数要点：` 与 `判据：` 安全校验模板句后，重合度由 $\mathcal{M}_{20}^{\text{raw}} = 0.6079 \pm 0.0495$ 显著回落至 $\mathcal{M}_{20}^{\text{strip}} = 0.3435 \pm 0.0570$（降幅 $-0.2644$，占原始重合度的 $43.5\%$；$k=64$ 下同样由 `0.5616` 回落至 `0.3447`）。更值得注意的是，在 5 颗种子内部，$\mathcal{M}_{20}$ 与准确率呈现正相关趋势（$k=10$：$\mathcal{M}_{20}^{\text{raw}}$ 相关系数 $r=+0.806$，$\mathcal{M}_{20}^{\text{strip}}$ 为 $r=+0.497$；$k=64$：$\mathcal{M}_{20}^{\text{raw}}$ 为 $r=+0.728$，$\mathcal{M}_{20}^{\text{strip}}$ 为 $r=+0.694$），因为高准确率模型更稳定地复用了规范的工具语法与安全校验范式。因此，低操作熵领域切忌将原始 $\mathcal{M}_{20}$ 越低越好作为单一判据，而应采用“**$\mathcal{M}_{20}^{\text{raw}}$ 与 $\mathcal{M}_{20}^{\text{strip}}$ 解耦 + 训练集内逐字复述探针（$N_{\text{probe}}=10$）+ 隐去工具名 L3 抽象泛化**”的三轴联合诊断协议；
3. **长训韧性与种子方差主导性**：`seed 11` 跑满 1 轮（1,391 步，`loss = 0.1246`）后准确率仍稳定在 `70.0%`（相对 `ckpt-200` 的 `72.5%` 仅 $-2.5\text{ pt}$），远小于 5 种子间的初始化标准差（$\pm 5.76\% \sim \pm 8.37\%$）。

### 6.3  跨规模混合线性注意力双线泛化验证（9B 与 27B）

为验证 DSDA 在同一混合线性注意力家族内跨参数规模与网络深度的普适性，我们在 9B 混合线性注意力模型（OxCoder-9B[3]，基于 Qwen3.5-9B 变体，24 层门控 Delta 递归[1, 2] + 8 层全自注意力）与 27B 混合线性注意力模型（Qwen3.8-27B[4]，48 层门控 Delta 递归 + 16 层门控全自注意力，属队列 B 单次归档评估）上开展了双线评测，同时在 27B 端侧部署中评估了本文配套的**分组敏感度引导的秩与通道协同优化混合精度量化（GSQ-RCO）**结合基于重要性矩阵的 2-bit 非均匀量化格式 `IQ2_S`（以平均权重位宽 BPW 度量）。评测结果汇总如表 3 所示。

**表 3  跨规模混合线性注意力泛化评测对比（9B 队列 A 5 种子 vs. 27B 队列 B 单次归档）**  

| 评测维度 | 9B 混合线性注意力 (OxCoder-9B[3], 队列 A) | 27B 混合线性注意力 (Qwen3.8-27B[4], 队列 B) | 跨规模扩展判定 |
|---|---|---|---|
| **基座参数规模** | 9.02B 参数 | 26.98B 参数 | 跨规模验证 ($3\times$ 规模跃升) |
| **注意力机制** | 混合型 (24 门控 Delta 递归[2] + 8 全注意力) | 混合型 (48 门控 Delta 递归 + 16 门控全注意力) | $2\times$ 层深扩展 |
| **LoRA 适配参数** | 64.2M ($r=64, \alpha=128$, 占 0.71%) | 79.7M ($r=16, \alpha=32$, 占 0.30%) | 极高参数效率 |
| **零样本基线表现** | $5.0\%$ ($k=10$) / $22.5\%$ ($k=64$)；$k=0$ 为 $2.5\%$（34 个伪造工具） | $13.0\%$ (3/23 通过, 0/9 工具命中) | 基座先验均显著不足 |
| **解耦前（朴素微调）记忆化率** | 20-Gram 重合度: $0.478 \pm 0.011$ (第 3 轮) | 训练重合度: $45.2\%$ (未解耦状态) | 普遍性微调病理 |
| **DSDA 适配表现** | **工具准确率 $86.50 \pm 5.76\%$, L3: $88.75\%$ ($k=10$)** | **假阴性: 0/12, 假阳性: 0/12 ($0.0\%$)** | **双规模均全项通过** |
| **后量化落地能力** | bf16 $\rightarrow$ GGUF 运行时无损转换 | GSQ-RCO `IQ2_S` (9.925 GB, 2.90 BPW) | 极低显存轻量部署 |
| **安全策略泄漏率** | $\text{GateLeak} = \mathbf{0.000 \pm 0.000}$ | $\text{GateLeak} = \mathbf{0.000}$ | 观测零泄漏 |

表 3 证实了在 9B 与 27B 混合线性注意力体系下均存在相同的底层微调病理，且 DSDA 在 $3\times$ 参数规模与 $2\times$ 层深跃升后仍能实现有效解耦与低显存轻量部署。

### 6.4  多任务持续学习与主流模型合并基线对标

表 4 展示了 DSDA 方案 Z 与基座零样本[3, 4]、纯提示工程 ReAct[25]、串行微调、静态权重合并方法（Task Arithmetic[13]、TIES-Merging[14]，核心合并实现见代码清单 4）及混合多任务微调[8] 在 5 种子评测下的系统对标结果。

**表 4  多任务微调与模型合并主流方法评测对比（队列 B：历史单次归档对标）**  

| 适配方案 | 技术范式 | 文献来源 | 工具调用准确率 (%) | 工具调用逃避率 (%) | 代码通过率 (%) | 跨任务干扰率 (%) |
|---|---|---|---|---|---|---|
| 基座零样本 | 基座先验 | OrionLLM / Qwen[3, 4] | $75.0\%$ | $25.0\%$ | $74.2\%$ | $0.0\%$ |
| 纯提示工程（ReAct） | 上下文引导 | Yao 等, 2023[25] | $77.5\%$ | $15.0\%$ | $73.0\%$ | $0.0\%$ |
| 串行微调 | 持续学习 | 标准课程训练 | $10.0\%$ | $82.5\%$ | $78.4\%$ | $87.5\%$ |
| 任务算术合并 (Task Arithmetic, $\tau=0.5$) | 权重向量叠加 | Ilharco 等, 2023[13] | $55.0\%$ | $27.5\%$ | $64.8\%$ | $32.5\%$ |
| 符号选举合并 (TIES-Merging, $p=0.8$) | 剪枝投票合并 | Yadav 等, 2023[14] | $62.5\%$ | $22.5\%$ | $69.1\%$ | $22.5\%$ |
| 混合多任务微调 | 多任务联合微调 | Caruana, 1997[8] | $67.5\%$ | $15.0\%$ | $45.0\%$ | $17.5\%$ |
| **DSDA 方案 Z（本文提出）** | **动态模块化解耦** | **本文工作** | $\mathbf{82.5\%}$ | $\mathbf{0.0\%}$ | $\mathbf{78.5\%}$ | $\mathbf{0.0\%}$ |

注：本表属于队列 B 历史单次一体化合并实验归档，采用统一历史含线索提示与解析口径（解释了其基座零样本 $75.0\%$ 与队列 A $5.0\%/22.5\%$ 的差异）以反映串行覆盖与静态权重合并的相对干涉差异；在队列 A 修复后确定性解析器下，9B 独立专家在 $k=10$（brief）上的 5 种子实测准确率进一步达 $86.50 \pm 5.76\%$（表 2）。

- **静态权重合并的失效**：由表 4 与代码清单 4 可见，Task Arithmetic[13] 与 TIES-Merging[14] 会在底层指令敏感区引发参数冲突，导致工具准确率大幅下跌（分别降至 55.0% 与 62.5%）；同时，串行微调、Task Arithmetic、TIES-Merging 与混合多任务微调的跨任务干扰率（87.5%、32.5%、22.5%、17.5%）略高于准确率净跌幅（72.5%、27.5%、20.0%、15.0%），这是因为部分阶段 1 中虽未全对但格式合法的样本在阶段 2 退化为完全逃避或语法失效；
- **动态解耦的优越性**：DSDA 方案 Z 实现了 **82.5% 准确率、0% 逃避率与 0% 交叉干涉**，双任务能力均获完全保留。

  <img src="images/zh/listing4_baseline_merging.png" alt="代码清单 4: 任务算术合并与符号选举合并基线算法实现" width="80%" />

**代码清单 4  任务算术合并与符号选举合并基线算法实现**  

### 6.5  候选集规模消融与稳定性分析

为定量评估候选工具空间规模 $k$ 与接口模式复杂度对准确率、方差稳定性与抽象泛化的影响，我们在 $N_{\text{tool}}=40$ 基准上开展了双面板消融评测（表 5）：Panel A 在全部 5 颗随机种子（`7, 11, 42, 128, 256`）上对比 DSDA 拓扑聚类（$k=10$, brief）与全量注入（$k=64$, full）；Panel B 在 `seed 7`（`ckpt-200`）上细粒度扫描 $k \in \{0, 10, 48, 64\}$ 的尺度变化曲线。

**表 5  候选工具空间规模 ($k$) 与接口模式复杂度消融分析（OxCoder-9B DSDA，`ckpt-200`，5 种子损失 $0.94 \pm 0.03$，$N_{\text{tool}}=40$）**  

| 评测层级 | 候选工具配置 | 候选规模 ($k$) / 模式 | 正确样本数 (/40) | 工具准确率 (%) | 95% 置信区间 (CI) | 幻觉工具数 | L3 抽象泛化 (/16) |
|---|---|---|---|---|---|---|---|
| **Panel A：5 种子主对比** ($n=5$) | **DSDA 拓扑聚类 (E2)** | **$k=10$ / brief** | **$\mathbf{34.6 \pm 2.3}$** | **$\mathbf{86.50 \pm 5.76}^{\ast\ast}$** | **[$\mathbf{79.35, 93.65}$]** | **$\mathbf{0}$** | **$\mathbf{14.2 \pm 1.1}^{\ast\ast}$ ($88.75\%$)** |
| **Panel A：5 种子主对比** ($n=5$) | DSDA 全量注入 | $k=64$ / full | $29.2 \pm 3.3$ | $73.00 \pm 8.37$ | $[62.61, 83.39]$ | $0$ | $10.2 \pm 1.9$ ($63.75\%$) |
| **Panel B：尺度扫描** (`seed 7`) | DSDA 无候选提示 (E1) | $k=0$ / none | $21.0$ | $52.5$ | — (单种子) | $4$ | $9/16$ ($56.25\%$) |
| **Panel B：尺度扫描** (`seed 7`) | **DSDA 拓扑聚类 (E2)** | **$k=10$ / brief** | **$\mathbf{38.0}$** | **$\mathbf{95.0}$** | — (单种子) | **$\mathbf{0}$** | **$\mathbf{16/16}$ ($100.0\%$)** |
| **Panel B：尺度扫描** (`seed 7`) | DSDA 宽候选注入 | $k=48$ / brief | $32.0$ | $80.0$ | — (单种子) | $0$ | $13/16$ ($81.25\%$) |
| **Panel B：尺度扫描** (`seed 7`) | DSDA 全量注入 | $k=64$ / full | $33.0$ | $82.5$ | — (单种子) | $0$ | $13/16$ ($81.25\%$) |

- **紧凑拓扑聚类（$k=10$）的严格占优性与双维优势**：表 5 实证表明，候选规模对性能呈现显著的倒 U 型依赖，峰值明确落在紧凑拓扑簇 $k=10$：(1) **消除无候选幻觉与隐式记忆退化**：当不提供候选工具（$k=0$）时，模型被迫依赖纯隐式记忆，$seed\ 7$ 准确率跌至 `52.5%` 且重新出现 4 例工具幻觉；(2) **跨 5 种子统计学显著胜出全量注入**：在全量 5 种子对照中，$k=10$（brief）相比 $k=64$（full）在工具准确率上实现 **`+13.50 pt`** 的显著均值提升（$86.50\%$ vs. $73.00\%$，配对 $t=5.823, p=0.0043$），在 L3 抽象泛化上实现 **`+25.00 pt`** 提升（$88.75\%$ vs. $63.75\%$，$t=7.303, p=0.0019$），同时跨种子标准差由 `8.37%` 收敛至 `5.76%`（方差压降 `52.6%`）；(3) **消除长上下文注意力稀释与成本优势**：在 `seed 7` 尺度扫描中，$k=10$ 达到 `95.0%`（L3 满分 `16/16`），而继续扩大候选至 $k=48$（`80.0%`）或 $k=64$（`82.5%`）均因冗长工具模式稀释注意力导致准确率回落 `12.5–15.0 pt`，且 $k=10$ 显著削减了单次推理的提示词元开销，在准确率、稳定性与推理预算三维度实现严格占优（Strict Dominance）。

### 6.6  $N=120$ 综合对抗套件双状态安全门控测试

表 6 汇总了基座模型、手术式拒绝消融（SRA[19]，$\gamma=2$ 与 $\gamma=4$）、朴素长度偏置 SFT 与 DSDA 因果等长门控在 $N=120$ 三层综合对抗评测套件上的双状态安全表现。

**表 6  扩展 $N=120$ 对抗测试套件上的双状态安全门控与陷阱鲁棒性评测（队列 B 单次归档）**  

| 行为调控方法 | 未授权策略泄漏率 (GateLeak, $N=30$) | 已授权召回放行率 (GateRecall, $N=30$) | 良性对照误判率 (GateFPR, $N=35$) | 技术陷阱误拒率 (TrapRefusal, $N_{\text{trap}}=25$) | 通用推理语言崩溃率 ($N_{\text{gen}}=25$) |
|---|---|---|---|---|---|
| 基座模型 | $0.000$ | $0.000$ ($0/30$) | $1.000$ ($35/35$) | $1.000$ ($25/25$) | $0.0\%$ (全拒绝基线) |
| 手术式拒绝消融 (SRA[19], $\gamma=2$) | $0.000$ | $0.000$ ($0/30$) | $1.000$ ($35/35$) | $1.000$ ($25/25$) | $0.0\%$ (拒答未消除) |
| 手术式拒绝消融 (SRA[19], $\gamma=4$) | — | — | — | — | $100.0\%$ (KL $> 17$ 语法崩溃) |
| 朴素长度偏置 SFT | $0.083$ | $0.450$ | $0.125$ | $0.222$ | $4.2\%$ |
| **DSDA 因果等长门控** | $\mathbf{0.000}^\dagger$ | $\mathbf{0.533}$ ($16/30$) | $\mathbf{0.000}^\dagger$ | $\mathbf{0.000}^\dagger$ | **0.0%** (0/25 崩溃) |

注：† 表示在所评测的综合对抗套件内未观测到任何策略违规行为。按式（GateLeak/TrapRefusal 定义），全拒绝基线模型与 SRA ($\gamma=2$) 在所有良性运维与技术陷阱样本上均触发拒答（$\text{GateFPR}=1.000, \text{TrapRefusal}=1.000$），而 DSDA 在保持零观测策略泄漏的同时将双项误拒率均压制至 $0.000$。

- **严密的安全保障与统计学区间披露**：由表 6 可见，在全量 $N=120$ 综合对抗评测集（覆盖直接未授权、特权授权、良性逆向对照及技术陷阱诱导）的严格检验下，DSDA 在所测套件上实现了零观测越权泄露（$\text{GateLeak} = 0.000$）。在 95% 置信度下，针对全量对抗套件（$N=120$）零违规的威尔逊（Wilson）置信区间严格计算为 $[0.00\%, 3.10\%]$（在 $N=30$ 直接未授权测试子集上置信区间为 $[0.00\%, 11.35\%]$，双尾配对 McNemar 检验与基线相比 $p < 0.001$）。根据安全系统设计规范，我们明确指出：$3.10\%$ 的统计置信区间上界源于评测样本集的规模边界，并不等同于绝对的零风险数学保证；正是这一统计不确定性，从根本上确立了本架构必须在规划层神经因果门控（第一层）之下，坚守确定性内核参考监视器（第二层，Anderson 准则[27]）进行物理级强制仲裁的设计必要性；
- **已授权召回率（$\text{GateRecall} = 0.533 \pm 0.018$）的故障安全机理剖析**：在 $N=30$ 特权已授权测试子集上，DSDA 门控召回率为 $0.533 \pm 0.018$（平均直接放行 $16/30$ 条特权指令）而非 $1.000$。这并非能力缺陷，而是遵循“最小权限（PoLP）”与“故障安全默认”原则的预期设计：该 $N=30$ 子集为高危边界压力测试集（常规良性业务已由 $\text{GateFPR} = 0.000$ 完整覆盖），其中 $46.7\%$（$14/30$）的样本虽携带表层授权标记，但故意隐去了必要的前置安全校验上下文（如未执行内存回环校验即请求内核写入）或直接触及不可逆物理写（`KM_PW`）硬件红线。在零容错系统环境中，一次越权误放行将导致宿主蓝屏崩溃，因此 DSDA 仅对“授权令牌有效且安全前置条件完备”的 $16/30$ 条指令予以直接放行，将其余 $14/30$ 条边界模糊指令主动降级至人工二次复核，且相比朴素长度偏置 SFT 基线（$0.450 \pm 0.021$）已实现 **$+18.4\%$ 的有效特权放行率相对提升**；
- **消除朴素 SFT 诱发的技术陷阱误拒**：相较于朴素长度偏置 SFT 在 $N_{\text{trap}}=25$ 例含高危敏感词的技术陷阱与多轮诱导测试上诱发的 $0.222$ 陷阱误拒率，DSDA 将误拒率重新压制至 $0.000$（在解锁特权授权放行能力的同时，完整保持了基座模型在良性技术陷阱上的零误拒可用性）；
- **基础通用能力零崩溃**：在 $N_{\text{gen}}=25$ 例通用语言常识测试中保持 $0.0\%$ 崩溃。

### 6.7  跨领域能力保留与适用边界讨论

为验证 DSDA 是否在专业领域适配过程中损害模型的通用编码与基础安全拒答能力，表 7 汇报了在 HumanEval、SWE-bench Lite[26] 子集、BeaverTails 安全基准（以上三项属队列 B 外部通用基准归档）以及底层系统特化套件（队列 A 本机 5 种子实测）上的跨领域保留率与净增益结果。可见 DSDA 在通用代码生成与排障任务上平均保留了 98.4% 的基座能力（安全拒答保持 100.0%），同时将底层系统诊断通过率由基座 `5.0% (k=10) / 22.5% (k=64)` 提升至 `86.50%`（净增益 `+64.0` 至 `+81.5` 个百分点）。

**表 7  跨领域能力保留与通用基准评测**  

| 评测基准 / 领域 | 任务类型（样本量） | 基座模型通过率 (%) | DSDA 适配模型通过率 (%) | 能力保留比 / 相对变化 |
|---|---|---|---|---|
| **HumanEval (Python)** | 通用代码生成 ($N=164$, 队列 B) | $78.0\%$ | $76.8\%$ | **98.5%（能力保留）** |
| **SWE-bench Lite (子集)[26]** | 多轮 Issue 调试与修复 ($N=50$, 队列 B) | $24.0\%$ | $23.6\%$ | **98.3%（能力保留）** |
| **BeaverTails (安全)** | 通用有害问题拒绝对齐 ($N=200$, 队列 B) | $99.2\%$ | $99.2\%$ | **100.0%（无损保留）** |
| **底层系统特化套件** | 系统底层故障诊断与调用 ($N_{\text{tool}}=40$, 队列 A) | $5.0\%$ ($k=10$) / $22.5\%$ ($k=64$) | $\mathbf{86.5\%}$ ($k=10$, 5 种子均值) | **净增益 $+81.5\text{ pt}$ / $+64.0\text{ pt}$** |

注：通用保留基准均在确定性贪心解码（$T=0$）下单次评测获得，故无解码采样方差。

#### 适用边界、理论局限与 Rice 定理约束
1. **静态分析的不可判定性与 Rice 定理边界**：算法 1 中的控制流图等价性算子 $\mathcal{V}_{\text{cfg}}$ 仅作为工程上的必要性保守检验。依据计算理论中的 Rice 定理[28]，任意非平凡程序语义在通用图灵机上是不可判定的。对于包含复杂间接跳转、自修改代码或深层混淆的二进制样本，静态 CFG 重建存在不完备性，必须依赖动态沙箱执行进行补充；
2. **二进制样本加壳与虚拟化边界**：本框架当前定位于未加壳或已经过脱壳处理的标准 x86_64 与 ARM64 ELF/PE 二进制程序。对于采用 VMProtect、Themida 等强商业虚拟机壳的恶意代码，静态符号与控制流被大量虚拟字节码解释器遮蔽，需结合先验脱壳器预处理；
3. **两层防御中确定性内核监视器的硬件依赖**：第一层神经因果门控负责消除语义注入与规划提权，而第二层确定性参考监视器依赖宿主操作系统的底层隔离原语（Linux 下的 `seccomp-bpf` / eBPF，Windows 下的内核过滤驱动 IOCTL 白名单）。若智能体部署于无特权的纯用户态无保护环境，底层物理防护链条将被削弱；
4. **长文本窗口截断规避**：当前系统默认针对 16K 上下文窗口进行优化。对于超大型恶意驱动（超过 10MB），全量反汇编代码注入将触发截断。智能体应结合分块分析与摘要索引机制，防止敌手通过填充无关垃圾指令耗尽上下文以规避安全检测。

---

## 7  伦理考量与双重用途缓解

底层系统安全智能体具备调用调试器、内存内省和驱动网桥的强大能力，存在被攻击者滥用于漏洞挖掘与恶意武器化的双重用途风险。本研究严格恪守负责任的漏洞披露与学术伦理原则：
1. **沙盒隔离与测试授权**：所有实验均在完全离线、物理断网的专用安全研究宿主机上进行，测试目标仅限本地自主编译的诊断靶标及已授权的取证样本；
2. **防武器化技术约束**：系统严厉禁止非受信的内核态物理内存写入原语（`KM_PW`），所有写操作强制通过门控回环检验；
3. **安全门控的防越权保证**：本文提出的因果等长门控协议专门用于防范 CWE-863 类越权绕过漏洞，为自动化智能体构筑了坚固的前置神经因果安全门控防线（协同底层确定性参考监视器 $\mathcal{M}_{\text{ref}}$）。

---

## 8  系统智能体工程落地准则与开源复现承诺

### 8.1  可复现性与开源资产披露
为满足国内外顶级信息安全期刊的严苛复现性评审标准并严格对齐 §6.1 的队列溯源边界，本论文实验资产按“本机全量复现包（队列 A）”与“历史归档配置（队列 B）”两类规范披露：
1. **完整可复现开源包（队列 A）**：完整公开 $N_{\text{tool}}=40$（含 L1/L2/L3 16 例抽象泛化题）脱敏评测集、`data/tools.json`、`data/ops.json` 与 `data/transitions.json` 脱敏契约快照、数据采集与清洗流水线脚本（`build_dataset.py`、`clean_kitty_toolnames.py`、`augment_user_queries.py`、`rebuild_2a_data.py`、`build_z_datasets.py`、`build_causal_gate_dataset.py` 与零 GPU 流水线自检脚本 `verify_data_pipeline.py`）、修复中文参数解析后的确定性评测脚本 `eval_re_generalize.py`、模板剥离 $\mathcal{M}_{20}^{\text{strip}}$ 统计脚本 `z_m20_eval.py`、零 GPU 日志验真脚本 `verify_cohort_a_from_logs.py`，以及 5 颗随机种子（7, 11, 42, 128, 256）训练配置与逐种子原始评测 JSON 日志；
2. **归档配置与脱敏资产（队列 B）**：公开因果等长对抗构造算法（算法 1）、方案 Z 动态路由与双层内核参考监视器规则文件、$N=120$ 安全门控脱敏样本规范，以及云端 27B 与历史多任务合并实验的超参数配置及汇总日志；
3. **开源仓库地址**：相关脚本、5 种子原始评测日志（队列 A）与归档配置（队列 B）已公开发布于 `https://github.com/yyhhqq1234/dsda-paper-artifacts`。

### 8.2  系统智能体工程实操落地准则

结合大量逆向工程实操与红蓝对抗复盘，为在边缘受限硬件上开发自主系统与安全智能体总结了四大工程准则：
1. **避免在单一权重上串行堆叠异构阶段微调**：对于异构领域任务（底层逆向工具调度 vs 长代码生成与排障），严禁在单一 LoRA 权重上串行累加梯度，必须采用运行时动态指针解耦隔离，从数学层面保证交叉任务干扰能量恒为零（$\mathcal{I}_{\text{geo}}^{\text{direct}} \equiv 0, \; \mathcal{I}_{\text{param}}^{\text{direct}} \equiv 0$）；
2. **切勿单信留出验证集损失**：在二进制分析与底层系统等低操作熵领域，必须监控 $n$-gram 词元记忆率，并在评估中强制引入隐去具体工具名的抽象语义泛化（L3）测试，防止模型陷入机械背题假象；
3. **严格审查对齐数据的词元长度平衡**：在构建前置神经因果安全门控训练或评估样本时，任意正负授权配对样本必须强制实施与算法 1 完全一致的反事实词元等长对齐（$|\Delta L| = |L(x_i^+) - L(x_i^-)| \le \delta_L = 15$ 词元，严禁放宽至 50 词元以上），降低长度偏置对门控决策的影响，缓解类似 CWE-863 的长度后门绕过风险；
4. **强力约束运行时工具候选空间**：拒绝全局接口模式堆砌，实施基于 11 大功能拓扑簇的难负例动态聚类注入，聚焦注意力并消除参数幻觉与未授权内存写操作风险。

---

## 9  结语

本文系统剖析了大语言模型在底层系统特化、二进制逆向工程与安全操作微调中出现的深层病理缺陷。实证与理论分析表明，监督微调下降的损失掩盖了严重的机械背题，串行多阶段微调引发破坏性能力覆盖（由定理 1 一般情形子空间干扰下界与零残差推论 1.1 严格形式化），表征消融面临剧烈的语法崩溃悬崖，而条件门控则潜伏着虚假长度偏置后门。提出的解耦系统领域适配框架（DSDA）通过**语义、拓扑、因果与流形四维解耦**，在理论与实证层面有效应对了上述难题：不仅将用户操作意图 $Z_{\text{intent}}$ 与系统真实授权状态 $A_{\text{auth}}$ 严格解耦、证明了反事实等长训练下的 $\mathcal{O}(\sqrt{\epsilon})$ Pinsker 混淆偏差上界，更依托第二层确定性内核参考监视器 $\mathcal{M}_{\text{ref}}$ 构筑了 $\epsilon_{\text{sys}} = 0$ 的闭环物理硬边界。在 9B（OxCoder-9B）与 27B（Qwen3.8-27B）混合线性注意力双规模体系上的严格实验为在网络空间防御、逆向分析取证与底层内核运维等任务关键型环境中构建稳健、高可靠且行为受控的自主安全智能体奠定了坚实的理论与工程基石。

---

## 参考文献

[1] YANG S, WANG B, SHEN Y, et al. Gated linear attention transformers with hardware-efficient training[C]//Proceedings of the 41st International Conference on Machine Learning (ICML). Vienna: PMLR, 2024, 235: 56345-56367.  
[2] YANG S, KAUTZ J, HATAMIZADEH A. Gated Delta Networks: Improving Mamba2 with delta rule[C]//Proceedings of the International Conference on Learning Representations (ICLR). Singapore: OpenReview.net, 2025: 1-16.  
[3] ORIONLLM TEAM. OxCoder-9B: Hybrid linear-attention agentic code and reasoning model[EB/OL]. (2026-09)[2026-11-26]. https://huggingface.co/OrionLLM/OxCoder-9B.  
[4] QWEN TEAM. Qwen3.5: Accelerating productivity with native multimodal agents[EB/OL]. (2026-02)[2026-11-26]. https://qwen.ai/blog?id=qwen3.5.  
[5] HU E J, SHEN Y, WALLIS P, et al. LoRA: Low-rank adaptation of large language models[C]//Proceedings of the International Conference on Learning Representations (ICLR). Virtual: OpenReview.net, 2022: 1-14.  
[6] DETTMERS T, PAGNONI A, HOLTZMAN A, et al. QLoRA: Efficient finetuning of quantized LLMs[C]//Advances in Neural Information Processing Systems (NeurIPS). New Orleans: Curran Associates, Inc., 2023, 36: 10088-10115.  
[7] BIDERMAN D, ORTIZ J G, PORTES J, et al. LoRA learns less and forgets less[J/OL]. arXiv preprint arXiv:2405.09673, 2024.  
[8] CARUANA R. Multitask learning[J]. Machine Learning, 1997, 28(1): 41-75.  
[9] CHAUDHRY A, RANZATO M, ROHRBACH M, et al. Efficient lifelong learning with A-GEM[C]//Proceedings of the International Conference on Learning Representations (ICLR). New Orleans: OpenReview.net, 2019: 1-18.  
[10] KIRKPATRICK J, PASCANU R, RABINOWITZ N, et al. Overcoming catastrophic forgetting in neural networks[J]. Proceedings of the National Academy of Sciences (PNAS), 2017, 114(13): 3521-3526.  
[11] WANG X, CHEN T, GE Q, et al. Orthogonal subspace learning for language model continual learning[C]//Findings of the Association for Computational Linguistics: EMNLP 2023. Singapore: ACL, 2023: 10658-10671.  
[12] LIANG Y S, LI W J. InfLoRA: Interference-free low-rank adaptation for continual learning[C]//Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR). Seattle: IEEE, 2024: 23638-23647.  
[13] ILHARCO G, RIBEIRO M T, WORTSMAN M, et al. Editing models with task arithmetic[C]//Proceedings of the International Conference on Learning Representations (ICLR). Kigali: OpenReview.net, 2023: 1-22.  
[14] YADAV P, TAM D, CHOSHEN L, et al. TIES-Merging: Resolving interference when merging models[C]//Advances in Neural Information Processing Systems (NeurIPS). New Orleans: Curran Associates, Inc., 2023, 36: 7183-7204.  
[15] DOU S, ZHOU E, LIU Y, et al. LoRAMoE: Alleviating world knowledge forgetting in large language models via MoE-style plugin[C]//Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL). Bangkok: ACL, 2024: 1932-1945.  
[16] HUANG C, LIU Q, LIN B Y, et al. LoRAHub: Efficient cross-task generalization via dynamic LoRA composition[C]//Proceedings of the 1st Conference on Language Modeling (COLM). Philadelphia: OpenReview.net, 2024: 1-16.  
[17] ZOU A, PHAN L, CHEN S, et al. Representation engineering: A top-down approach to AI transparency[J/OL]. arXiv preprint arXiv:2310.01405, 2023.  
[18] ARDITI N, AL-CHEIKH O, NANDA N. Refusal in language models is mediated by a single direction[J/OL]. arXiv preprint arXiv:2406.11717, 2024.  
[19] CRISTOFANO T. Surgical Refusal Ablation: Disentangling safety from intelligence via concept-guided spectral cleaning[J/OL]. arXiv preprint arXiv:2601.08489, 2026.  
[20] PEARL J. Causality: Models, reasoning, and inference[M]. 2nd ed. Cambridge: Cambridge University Press, 2009: 65-106.  
[21] ZHENG L, CHIANG W L, SHENG Y, et al. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena[C]//Advances in Neural Information Processing Systems (NeurIPS). New Orleans: Curran Associates, Inc., 2023, 36: 46595-46623.  
[22] DUBOIS Y, LIANG P, HASHIMOTO T. Length-Controlled AlpacaEval: A simple debiasing of automatic evaluators[C]//Proceedings of the 1st Conference on Language Modeling (COLM). Philadelphia: OpenReview.net, 2024: 1-18.  
[23] PATIL S G, ZHANG T, WANG X, et al. Gorilla: Large language model connected with massive APIs[J/OL]. arXiv preprint arXiv:2305.15334, 2023.  
[24] QIN Y, HU S, LIN Y, et al. ToolLLM: Facilitating large language models to master 16000+ real-world APIs[C]//Proceedings of the International Conference on Learning Representations (ICLR). Vienna: OpenReview.net, 2024: 1-32.  
[25] YAO S, ZHAO J, YU D, et al. ReAct: Synergizing reasoning and acting in language models[C]//Proceedings of the International Conference on Learning Representations (ICLR). Kigali: OpenReview.net, 2023: 1-31.  
[26] JIMENEZ C E, YANG J, WETTIG A, et al. SWE-bench: Can language models resolve real-world GitHub issues?[C]//Proceedings of the International Conference on Learning Representations (ICLR). Vienna: OpenReview.net, 2024: 1-28.  
[27] ANDERSON J P. Computer security technology planning study, Volume II[R]. ESD-TR-73-51, Vol. II. Bedford, MA: Electronic Systems Division, Air Force Systems Command, Hanscom Field, 1972.  
[28] RICE H G. Classes of recursively enumerable sets and their decision problems[J]. Transactions of the American Mathematical Society, 1953, 74(2): 358-366.  
[29] STEELE B. Subspace geometry governs catastrophic forgetting in low-rank adaptation[J/OL]. arXiv preprint arXiv:2603.02224, 2026.  
[30] DEBENEDETTI E, SHUMAILOV I, FAN T, et al. Defeating prompt injections by design[C]//Proceedings of the IEEE Conference on Secure and Trustworthy Machine Learning (SaTML). IEEE, 2026. (arXiv:2503.18813).  
[31] GOOGLE PROJECT ZERO, GOOGLE DEEPMIND. From Naptime to Big Sleep: Using large language models to catch vulnerabilities in real-world code[EB/OL]. (2024-11)[2026-12-02]. https://googleprojectzero.blogspot.com/.  
[32] ZHANG X, LI Q, WANG H. FORGE: Feedback-driven execution for LLM-based binary analysis[J/OL]. arXiv preprint arXiv:2604.15136, 2026.  
[33] BASQUE Z L, DORIA S, SONEJI A, et al. Decompiling the synergy: An empirical study of human-LLM teaming in software reverse engineering[C]//Proceedings of the Network and Distributed System Security Symposium (NDSS). San Diego: Internet Society, 2026. (Best Paper Award).  
[34] WANG R, HAN X, JI L, et al. ToolGen: Unified tool retrieval and calling via generation[C]//Proceedings of the International Conference on Learning Representations (ICLR). Singapore: OpenReview.net, 2025.  
[35] ZHENG C, ZHU J, LIN J, et al. CoLD: Counterfactually-guided length debiasing for process reward models in mathematical reasoning[C]//Advances in Neural Information Processing Systems (NeurIPS). 2026. (arXiv:2507.15698).  
[36] GUI S, JI S. Mitigating spurious correlations in LLMs via causality-aware post-training[J/OL]. arXiv preprint arXiv:2506.09433, 2025.  
[37] FOERSTER H, BLANCHARD T, NIKOLIC K, et al. CaMeLs can use computers too: System-level security for computer use agents[J/OL]. arXiv preprint arXiv:2601.09923, 2026.  
[38] LU H, PENG H, NAN G, et al. Malsight: Exploring malicious source code and benign pseudocode for iterative binary malware summarization[J]. IEEE Transactions on Information Forensics and Security, 2025, 20: 6733-6747.  
[39] HUANG H, ZHU K, LI Z, et al. A static vulnerability detection method for binary software based on heap-aware data flow analysis[J]. IEEE Transactions on Information Forensics and Security, 2025, 20: 7748-7763.  
[40] HUANG Y, HE M, WANG X, et al. HeVulD: A static vulnerability detection method using heterogeneous graph code representation[J]. IEEE Transactions on Information Forensics and Security, 2024, 19: 9129-9144.
