## Objective Task — Question

Identify the two major listeria outbreaks in the United States in 2024 that resulted in deaths. For each outbreak, provide the name of the company involved and the number of deaths reported. Then, state which outbreak resulted in more deaths.

Rubric Tree. Figure 7 shows the rubric tree for this task. All nodes are CRITICAL: a failed leaf propagates a zero score up the tree.

<div style="text-align: center;"><img src="imgs/img_in_image_box_381_370_840_781.jpg" alt="Image" width="37%" /></div>


<div style="text-align: center;">Figure 7 Rubric tree for the listeria objective task (depth=4, seq. = sequential aggregation, par. = parallel aggregation). Blue-tinted nodes are internal aggregators; red-tinted leaf nodes require direct verification. A CRIT failure at any leaf zeros out the entire subtree above it.</div>


Example 2: FCC compliance reference. This example shows a wider, hierarchically grouped tree where internal aggregator nodes are NON-CRITICAL (their score is the average of their children) while leaf verifications are CRITICAL (each must be satisfied individually). The tree groups ten leaf checks under three thematic branches.

Objective Task — Question

A telecommunications company is creating a compliance reference guide for their network operations team regarding FCC regulatory requirements. The guide needs to document three specific categories of requirements:

1. Backup Power Duration Requirements: minimum backup power duration for (a) cell sites and (b) central offices that serve PSAPs.

2. NORS Reporting Timelines: the three mandatory timeframes for (a) initial notification after determining an outage is reportable, (b) initial outage report after discovering the outage, and (c) final outage report after discovering the outage.

3. PSAP Notification Requirements: for outages affecting 911 service, (a) initial notification timeframe to affected PSAPs, and (b) follow-up communication of additional material information.

For each category, provide the specific duration or timeframe required and include at least one authoritative reference URL.

Rubric Tree. Figure 8 shows the rubric tree. Internal nodes (blue) carry a NON-CRIT badge, indicating that their score is aggregated by averaging child scores; leaves (red) carry a CRIT badge and produce a binary 0/1 score on direct verification. This is a common pattern in our pipeline: requirements are grouped thematically, and a partial-credit aggregate is propagated up to the root.