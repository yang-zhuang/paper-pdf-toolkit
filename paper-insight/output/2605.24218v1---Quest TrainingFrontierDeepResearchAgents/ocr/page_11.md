<div style="text-align: center;"><img src="imgs/img_in_chart_box_152_159_368_294.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_390_158_605_293.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_627_159_843_293.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_151_298_367_455.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_389_296_605_468.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_865_159_1079_294.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_626_298_843_464.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_864_298_1079_467.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;">Figure 5 Ablation study on the effect of training stages. Score progression of QUEST-35B across three training stages. All results are based on agents using the context condenser.</div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_151_581_371_707.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_391_579_611_707.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_629_577_849_706.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_869_584_1085_705.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_150_718_370_843.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_390_718_609_842.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_630_719_847_841.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_870_719_1085_842.jpg" alt="Image" width="17%" /></div>


<div style="text-align: center;">Figure 6 Benchmark performance across different QUEST model sizes. For BrowseComp, HLE, and BrowseComp-Plus, we evaluate on subsets. For GAIA, we report results on GAIA-Text-103.</div>


our previous experiments, which allows us to study how performance changes as model size scales.

Surprisingly, as shown in Figure 6, downscaling model size does not lead to substantial degradation on most benchmarks, although overall performance generally improves with larger LLMs. Even a 2B model achieves competitive performance on fact seeking benchmarks such as HLE and GAIA, matching or even outperforming models like OpenAI-DeepResearch and o3 (OpenAI, 2025b,c) (e.g., o3 scores 24.9% on HLE and 70.5% on GAIA). This highlights the robustness of our synthetic data across model scales, as SFT alone yields strong performance even with a 2B model. However, this advantage does not fully transfer to benchmarks that heavily require report synthesis, such as DeepResearch Bench and LiveResearchBench, where the 2B model lags far behind. Overall, our findings suggest a promising direction for deploying small LLMs for fact seeking search tasks, while also highlighting the challenge of extending their capabilities to more open-ended settings.

## 7 Unsuccessful Attempts

In this section, we share some of our unsuccessful attempts during the preliminary experimental stage below, with the hope that these empirical insights will inform and benefit future efforts.

### 7.1 Search Result Prediction in Mid-training

Prior work (Zhang et al., 2025) has shown that search result prediction can be beneficial for search scenarios. Motivated by this, we incorporate a similar objective into our mid-training pipeline. Specifically, following Zhang et al. (2025), we summarize retrieved search results and formulate the task as next-token prediction