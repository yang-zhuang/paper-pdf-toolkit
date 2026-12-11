Algorithm 1 Detailed Training Procedure of FISSION-GRPO

Require: Policy $\pi_{\theta}$, Reference Policy $\pi_{\mathrm{ref}}$, Error Simulator $\mathcal{S}_{\phi}$

Require: Training dataset $\mathcal{D}$

Require: Hyperparameters: Learning rate $\eta$, KL coefficient $\beta$, Clip ratio $\epsilon$

Require: Group sizes: $G$ (Exploration), $G'$ (Fission/Correction)

Require: Thresholds: Buffer trigger $B_{\mathrm{trig}}$, Success score $R_{\mathrm{thresh}} = 1.0$

1: Initialize Corrective Sample Pool $\mathcal{B} \leftarrow \emptyset \triangleright$ Implemented as LIFO Stack

2: for iteration $k = 1, \ldots, K$ do

3: // STAGE 1: STANDARD EXPLORATION & MINING

4: Sample batch of user queries $x \sim \mathcal{D}$

5: Generate exploration group $\{\tau_i\}_{i=1}^{G} \sim \pi_{\theta}(\cdot | x)$

6: Compute rewards for each trajectory: $r_i \leftarrow R(\tau_i, t)$

▷ Eq. 2, simplified in pseudocode

7: Compute GRPO Advantages:

8: $\mu_R \leftarrow \frac{1}{G} \sum r_i$, $\sigma_R \leftarrow \mathrm{Std}(r_i)$

9: $\hat{A}_i \leftarrow \frac{r_i - \mu_R}{\sigma_R + \epsilon}$

10: Update Policy (Standard):

11: $\mathcal{L}_{\mathrm{GRPO}} \leftarrow \frac{1}{G} \sum_{i=1}^{G} \left[\min(\rho_i \hat{A}_i, \mathrm{clip}(\rho_i, 1 \pm \epsilon) \hat{A}_i) - \beta \mathbb{D}_{\mathrm{KL}}(\pi_{\theta} \|\pi_{\mathrm{ref}})\right]$

12: $\theta \leftarrow \theta + \eta \nabla_{\theta} \mathcal{L}_{\mathrm{GRPO}}$

13: // STAGE 2: SYNTHESIS & ACCUMULATION

14: Identify error set $\mathcal{E} = \{\tau_i \mid R_{\mathrm{corr}}(\tau_i) < R_{\mathrm{thresh}} \vee R_{\mathrm{fmt}}(\tau_i) = 0\}$

15: for each error trajectory $\tau_{\mathrm{err}} \in \mathcal{E}$ do

16: if $R_{\mathrm{fmt}}(\tau_{\mathrm{err}}) == 0$ then

17: $f \leftarrow \mathrm{GetFormatError}(\tau_{\mathrm{err}})$

18: else

19: $f \leftarrow \mathcal{S}_{\phi}(x, \tau_{\mathrm{err}}, \tau_{\mathrm{gt}})$ ▷ Generate diagnostic feedback

20: end if

21: Construct corrective context $x_{\mathrm{corr}} \leftarrow [x; \tau_{\mathrm{err}}; f]$

22: Compute Deduplication Key $k \leftarrow \mathrm{Hash}(x, \tau_{\mathrm{err}})$

23: if $k \notin \mathrm{Keys}(\mathcal{B})$ then

24: $Push(x_{\mathrm{corr}}) \rightarrow \mathcal{B}$ ▷ LIFO Push

25: end if

26: end for

27: // STAGE 3: FISSION-BASED REMEDIAL UPDATE

28: if $|\mathcal{B}| \geq B_{\mathrm{trig}}$ then

29: $X_{\mathrm{batch}} \leftarrow \mathrm{Pop}(B_{\mathrm{trig}})$ items from top of $\mathcal{B} \triangleright$ LIFO: Fetch freshest errors

30: Initialize batch loss $\mathcal{L}_{\mathrm{total}} \leftarrow 0$

31: for each corrective context $x_{\mathrm{corr}} \in X_{\mathrm{batch}}$ do

32: $Fission Resampling$:

33: Generate recovery group $\{\tau_j'\}_{j=1}^{\mathcal{G}'}$ ~ $\pi_{\theta}(\cdot | x_{\mathrm{corr}})$ Compute rewards $\{r_j'\}$ for recovery attempts

34: Compute Corrective Advantages:

35: $\mu_R \leftarrow \frac{1}{G} \sum r_j', \quad \sigma_R \leftarrow \mathrm{Std}(r_j')$

36: $\hat{A}_j' \leftarrow \frac{r_j' - \mu_R}{\sigma_R + \epsilon}$ ▷ Variance restored via Fission

37: Accumulate Gradients:

38: $\mathcal{L}_{\mathrm{corr}} \leftarrow \frac{1}{G'} \sum_{j=1}^{G'} \left[\min(\rho_j' \hat{A}_j', \ldots) - \beta \mathbb{D}_{\mathrm{KL}}\right]$

39: $\mathcal{L}_{\mathrm{total}} \leftarrow \mathcal{L}_{\mathrm{total}} + \mathcal{L}_{\mathrm{corr}}$

40: end for

41: $\theta \leftarrow \theta + \eta \nabla_{\theta} \mathcal{L}_{\mathrm{total}}$ ▷ Apply corrective update

42: end if

43: end for