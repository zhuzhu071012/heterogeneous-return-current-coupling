# 执行配置，不改变物理模型

PEC阶段最终通过后才启动CFRP阶段。第二阶段首个共享内存先导中，2020版RUNFEKO忽略--use-openmp-threading并转为默认MPI，随后请求凭据；脚本识别提示并只停止自己创建的进程树，尚未进入材料模型或主场扫。

继续采用官方localonly并行认证方式，仅在同一授权服务器启动MPI任务，无需收集或修改账户凭据。单独机器文件限定本机，MPI每rank的BLAS/OMP为1线程。先导必须与旧串行同几何结果的最大相对串扰差<1e-6才继续。几何、离散、加载、求解误差门槛均不变。

来源：[Altair并行版本说明](https://2021.help.altair.com/2021/feko/topics/feko/user_guide/utilities/run_parallel_feko_c.htm)。原失败stage2.py和启动日志保留，继续程序为stage2_localMPI_r1.py。

最终结局：localonly与localhost MPI先导均因Hydra proxy连接失败而退出，无有效场结果。后续stage2_serial_r3.py使用原先验证的单进程直接LU完成B2新增91点、B3配对24点。MKL16环境先导未提速。B3结束后依否定规则关闭调度器，未运行B4；没有遗留等待凭据或暂停调度器。ACA测试及排除原因见ACCELERATOR_CHECK.md。
