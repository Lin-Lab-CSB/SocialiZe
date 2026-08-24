- 1 **_SocialiZe_ : An open-source platform for programmable social visual stimulation** 

- 2 **and quantitative analysis of zebrafish social behavior** 

- 3 William Gagne<sup>1,3</sup> , Jingpin Liu<sup>1,3</sup> , Cindy Yang<sup>1</sup> , Ashenafee Mandefro<sup>1</sup> , Christine Tang<sup>1</sup> , Pauline Y 4 Shen<sup>1</sup> , Harry Park<sup>1</sup> ,Ashley Bi<sup>1</sup> , Qian Lin<sup>1,2*</sup> 

- 5 

- 6 _1 Department of Cell and Systems Biology, University of Toronto, Toronto, ON M5S 3G5, Canada_ 

- 7 _2 Institute of Biomedical Engineering, University of Toronto, Toronto, ON, Canada_ 

- 8 _3 These authors contributed equally._ 

- 9 

- 10 *Corresponding Author: Qian Lin 

- 11 **Email:** neuroqian.lin@utoronto.ca 

- 12 

13 

### 14 **Summary** 

- 15 Social interactions are inherently dynamic, requiring experimental approaches that combine 16 precise control of social cues with temporally resolved behavioral analysis. Juvenile zebrafish 17 offer unique opportunities to link such behavior to brain-wide neural activity, yet existing 18 approaches provide limited control and standardization of social stimuli and often rely on time19 averaged behavioral measures. Here we present _SocialiZe_ , an open-source platform for controlled 20 visual social stimulation and quantitative analysis of zebrafish social behavior. _SocialiZe_ integrates 21 programmable stimulus generation, behavioral tracking, and automated analysis within a modular 22 framework. The platform supports two complementary experimental configurations: biological23 motion-induced shoaling assays using moving virtual stimuli and naturalistic social preference 24 assays using video playback of conspecifics. To quantify social behavior across multiple temporal 25 scales, we developed an event-based analysis framework that identifies transient attraction 26 episodes from continuous behavioral recordings. Using juvenile zebrafish, we demonstrate that 27 biologically inspired moving-dot stimuli elicit discrete shoaling episodes that are largely obscured 28 by session-averaged metrics. Furthermore, application of _SocialiZe_ to developmental social 29 preference assays revealed progressive emergence of attraction toward video playback of 30 conspecifics between three and five weeks post-fertilization. Together, these results establish 31 _SocialiZe_ as a flexible platform for controlled social behavior experiments and provide a 32 quantitative framework for studying the temporal organization of social interactions. 

- 33 **Keywords:** Juvenile zebrafish, Social behaviors, Shoaling, Social preference, Biological motion, 34 Virtual fish, Social decision making 

- 35 

### 36 **Introduction** 

- 37 Animals constantly evaluate their social environment and adapt their behavior accordingly. Social 38 interactions are highly dynamic, with behavioral decisions continuously shaped by sensory inputs, 39 internal states, developmental stage, and the actions of surrounding individuals<sup>1,2</sup> . Consequently, 40 understanding social behavior requires experimental paradigms that capture these behavioral 41 dynamics while maintaining precise control over the sensory variables that shape social responses 42 3. 

- 43 Zebrafish provide a powerful model for studying visually guided social behavior<sup>4,5</sup> . In addition to 44 their optical transparency during early development, which enables large-scale neural imaging, 45 they display robust social behaviors, including shoaling and schooling<sup>6–11</sup> . Like humans, their 46 visual system is also highly tuned to detect social stimuli, such as motion and appearance<sup>6,12</sup> , and 47 they rely strongly on visual cues when responding to conspecifics<sup>13,14</sup> . Social behavior also emerges 

- 48 over development, making zebrafish particularly useful for linking behavioral maturation with 49 sensory processing and neural circuit function<sup>15,16</sup> . Importantly, juvenile zebrafish (3–6 weeks post50 fertilization, wpf) begin to exhibit robust social interactions<sup>12,17</sup> , while remaining sufficiently small 51 (estimated brain size ~0.8 × 1.5 × 0.8 mm<sup>3</sup> )<sup>18</sup> for future integration with whole-brain optical neural 

- 52 recording approaches. These features make juvenile zebrafish an ideal model for studying social 

- 53 behavior using whole-brain optical neural recordings.  However, flexible tools for presenting 

- 54 controlled social visual stimuli and quantifying the resulting behavioral responses in juvenile 55 zebrafish remain limited. 

- 56 Existing assays therefore require a choice about which visual features to isolate and which to preserve. Assays using real conspecifics preserve natural interactions and provide ethologically 57 relevant cues<sup>6</sup> . However, because stimulus animals behave autonomously, their behavior is 58 difficult to standardize across trials and individuals, which can limit precise experimental control 59 over the visual features that drive social behavior. Simple preprogrammed stimuli provide greater 60 reproducibility and allow specific features to be manipulated systematically<sup>19</sup> . In particular, 61 moving dots that reproduce fish-like motion can elicit shoaling even in the absence of other 62 naturalistic cues<sup>17,22,23</sup> . These stimuli are therefore useful for isolating motion-related 63 features, whereas naturalistic stimuli preserve a broader combination of social cues. In addition, 64 social responses can vary dynamically over time, with zebrafish transitioning between distinct modes 65 of social information processing, yet behavioral analyses often rely on aggregate measures that may 66 obscure this temporal structure<sup>21</sup> . A unified framework can therefore support both systematic 67 manipulation of social cues and measurement of transient attraction events across developmental 68 stages. 

- 69 Abstract and naturalistic stimuli therefore serve different experimental purposes. Simple moving 70 dots that reproduce fish-like motion provide precise control over stimulus properties such as size, 71 speed, and trajectory, making them suitable for the shoaling assay and for testing motion-related 72 cues. These simplified stimuli capture only a subset of the visual information available during 73 interactions with real animals. Zebrafish also respond to fish-like appearance, including the visual 74 presence of robotic conspecifics<sup>24</sup> . Videos of freely swimming zebrafish provide a 75 complementary stimulus for the social preference assay: they preserve a broader combination of 76 naturalistic appearance and movement while allowing standardized presentation across animals and 77 trials<sup>19</sup> . Combining these two stimulus classes makes it possible to examine distinct social 78 behaviors and levels of visual complexity without implying that appearance is tested independently 79 of motion in the video assay. 

- 78 To address these limitations, we developed _SocialiZe_ , an open-source platform for programmable 79 social visual stimulation and quantitative behavioral analysis in juvenile zebrafish. _SocialiZe_ 80 combines customizable stimulus generation, automated behavioral tracking, and flexible analytical 81 workflows within a unified framework. The platform allows users to manipulate abstract virtual 82 social stimuli, including stimulus size, motion, speed, and trajectory, and to quantify behavioral 83 responses from continuous recordings. By combining stimulus standardization with flexible 84 control over biologically relevant visual features, _SocialiZe_ provides a framework for studying 85 social behavior across different levels of stimulus complexity. In addition, we introduce an event86 based analytical approach that identifies transient attraction episodes, enabling social behavior to 87 be analyzed beyond simple time-averaged metrics. 

- 88 We demonstrate the utility of _SocialiZe_ using two complementary experimental paradigms. First, 89 we quantify shoaling behavior elicited by biologically inspired moving-dot stimuli. Second, we 

- 90 characterize the developmental emergence of social preference using videos of conspecifics. 91 Together, these experiments establish _SocialiZe_ as a flexible framework for controlled 92 investigation of juvenile zebrafish social behavior and provide a foundation for future integration 93 with closed-loop virtual reality and whole-brain neural recording approaches. 

94 

- 95 **Results** 

- 96 **_SocialiZe_ platform overview** 

- 97 _SocialiZe_ was designed to deliver two complementary classes of visual social stimuli: abstract 98 stimuli that isolate fish-like motion and naturalistic stimuli that preserve the appearance and 99 movement of real conspecifics. Zebrafish shoaling is characterized by individuals remaining close 

- 100 to and following one another, which may support foraging, predator avoidance, and stress 101 reduction<sup>8</sup> . Simple moving dots that reproduce fish-like motion can elicit shoaling responses in 102 zebrafish older than 3 weeks<sup>17,23</sup> and activate multiple brain regions associated with visual and 103 social processing<sup>23</sup> . _SocialiZe_ therefore incorporates programmable moving-dot stimuli to enable 104 controlled manipulation of motion-related features. Zebrafish are also attracted to fish-like 105 appearance, as demonstrated by their responses to robotic zebrafish<sup>24</sup> . To provide a more 106 naturalistic social stimulus, _SocialiZe_ additionally presents videos of freely swimming 107 conspecifics<sup>25,26</sup> . Together, these stimulus classes enable social responses to be examined across 108 different levels of visual complexity. 

- 109 The overall architecture of _SocialiZe_ is illustrated in **Figure 1A** , with the graphical user interfaces 110 for stimulus presentation and behavioral tracking shown in **Figure S1** and **Video S1** . The platform 111 integrates programmable visual stimulation, automated behavioral recording, online tracking, and 112 downstream behavioral analysis within a unified workflow. During experiments, visual stimuli are 113 presented either beneath or alongside freely swimming zebrafish, depending on the experimental 114 configuration, while an overhead camera continuously records behavioral responses. Following 115 behavioral recording, the positions of both the fish and the visual stimulus are extracted 116 automatically and converted into physical coordinates for downstream analysis. The analysis 117 pipeline generates both conventional behavioral metrics and temporally resolved behavioral 118 measurements, enabling transient social interactions to be quantified from continuous recordings. 

- 119 _SocialiZe_ supports two complementary experimental configurations. The first configuration is a 120 **shoaling assay** , in which programmable visual stimuli are presented to investigate social responses 121 driven primarily by biological motion ( **Figure 1B** ). Stimulus properties, including size, color, 122 speed, and trajectory, can be readily customized, allowing systematic manipulation of individual 123 visual features while maintaining full experimental reproducibility. 

- 124 The second configuration is a **social preference assay** , in which videos of freely swimming 125 conspecifics are presented as naturalistic visual stimuli ( **Figure 1C** ). This configuration preserves 126 the complex visual appearance and movement of real zebrafish while maintaining precise control 127 over stimulus presentation and experimental conditions. Together, these two experimental modes 

- 128 allow complementary investigation of motion-driven shoaling behavior and naturalistic social 129 preference within a common analytical framework.

# A 

## SocialiZe platform workflow 



<!-- Start of picture text -->
SocialiZe SocialiZe SocialiZe<br>Configuration Recording Online Tracking<br>N = yam N<br>(Optional)Dot Path ConspecificsVideo Eeeettings BehaviouralExperiment Tracking Display Coordinates<br>Assay Python<br>Shoaling Preference :<br>a oN<br>f f wy <— G — Lag<br>| ly = AIT<br>| \ | — ts<br>,? Us<br>a } Shoaling analysis Preprocessing Preference analysis<br>B Shoaling Configuration C Preference Configuration<br>Video stream Video stream<br>Camera | Camera<br>| |<br>Projector = Projector Hix.) | |<br>=i Jono Pa a<br>Stimuli control Stimuli control<br><!-- End of picture text -->

- 144 **<mark>Programmable configuration of fish-like motion stimuli in</mark>** **_<mark>SocialiZe</mark>_** 

- 145 In the shoaling-assay configuration, _SocialiZe_ provides flexible control over stimulus trajectory, 146 visual appearance, and movement dynamics, enabling systematic manipulation of visual social 147 cues across experimental conditions. 

- 148 The stimulus trajectory, defined as the spatial path followed by the stimulus, can be configured to 149 reproduce either recorded fish movement or mathematically generated motion ( **Figure 2A** ). To 150 reproduce fish-derived movement, with a trajectory that captures naturalistic movement patterns, 151 users can upload a sequence of coordinates extracted from recordings of freely swimming 152 zebrafish. Alternatively, built‑in parametrized functions allow the user to generate artificial 153 trajectories, including uniform circular paths and complex Lissajous curves ( **Figure S2A–B** ). 154 _SocialiZe_ therefore supports both data-derived and mathematically defined trajectories within the 155 same experimental framework. 

- 156 Stimulus appearance can be customized through four properties: shape, size, color, and opacity 157 ( **Figure 2B** ). Users can select either a circular dot or an elongated rectangular stick stimulus, which 158 provides a closer approximation of the elongated body shape of a fish. Dot size is specified by its 159 radius, whereas stick size is defined by its width and height. Stimulus color is defined using RGB 160 values, and opacity can be adjusted from 0% (fully transparent) to 100% (fully opaque). 

- 161 _SocialiZe_ also allows stimulus movement dynamics to be adjusted to approximate the intermittent 162 locomotion of zebrafish ( **Figure 2C** ). Zebrafish locomotion consists of discrete swim bouts, 163 characterized by rapid displacement separated by periods of relative stillness ( **Figure S2C** ). To 164 reproduce this temporal structure, _SocialiZe_ updates the stimulus position through discrete jumps 165 rather than continuous frame-by-frame displacement. The interval between consecutive positional 166 updates is controlled by a user-defined jump factor. Longer intervals produce more pronounced 167 step-like motion ( **Figure S2D-E** ), whereas shorter intervals approximate continuous movement 168 ( **Figure S2F** ). 

- 169 Users can additionally specify the target stimulus speed. For a given update interval, _SocialiZe_ 170 calculates the displacement required at each positional update to maintain the specified average 171 speed. Stimulus speed and update interval can therefore be manipulated while preserving a defined 

- 172 relationship between displacement and elapsed time. Together, these features provide systematic 173 control over the spatial, visual, and temporal properties of the stimulus. 



<!-- Start of picture text -->
A B<br>Naturalistic trajectory Shape<br>TrajectoryX|_Y | frame Oo<br>x2| y2| 2 --- - i i i oe Dot Stick<br>x3] y3} 3 WI w . Size<br>x5| y5} 5 a Sy i Bile<br>x6| y6| 6 Lyi © :: :i 11filsOo<br>Artificial trajectory —Radus Wath<br>yo _ Color Opacity<br>% @ “ SS, %<br>see veeeeeep i \ ‘oe #FFO000 Oo 100%<br>_<br>x(t) = Reos(t) #O0A1E9 50%<br>y(t) = Rsin(t) © ®<br>Cc<br>a a LO<br>Os 0.5s 1s 1.5s 2s 2.58 3s<br>Speed o500ms 8 2 2 2.<br>SS<br>3mm 2 2 co 2<br>500ms OG © GO ©<br>a a i ee |<br>Alsmm 0 OC OC CE<br><!-- End of picture text -->

- 186 **Shoaling behavior shows no significant age-dependent change from 3 to 5 wpf** 

- 187 To demonstrate the flexibility of _SocialiZe_ , we examined shoaling behavior in juvenile zebrafish 188 from 3 to 5 wpf using two minimal visual stimuli. Previous studies have shown that simple dot 189 stimuli can elicit robust shoaling when their motion kinetics mimic zebrafish swim bouts, even in 190 the absence of other naturalistic cues<sup>17,23</sup> . A subsequent study further demonstrated that a 2 mm 191 diameter dot stimulus with a bout frequency of 1.2 ± 1.6 Hz, a speed of 7.2 ± 1.7 mm/s, and high 192 acceleration optimally activates neuron populations in the dorsal thalamus (DT) involved in 193 biological motion detection<sup>23</sup> . Taking advantage of _SocialiZe_ 's stimulus configuration, we designed 194 our shoaling stimulation paradigm accordingly (2-mm diameter, 1.67-Hz bout frequency, and 6- 195 mm/s speed, **Figure S2E** ; see **Methods** ). In addition, we introduced a separate stimulus paradigm 

- 196 using an elongated stick stimulus<sup>22,25</sup> , which provides a simplified fish-like form with fish-like 197 motion. 

- 198 We first quantified fish-stimulus proximity using a frame-wise shoaling score relative to a 199 randomized baseline. Representative traces revealed that the shoaling score fluctuated over time 200 rather than remaining continuously elevated ( **Figure 3A** ), suggesting that shoaling responses 201 occurred during moment-to-moment discrete periods. We therefore calculated the average 202 shoaling score within 30 s windows to identify periods of elevated fish-stimulus proximity (see 203 **Methods** ). During the window with the highest average score, the fish closely followed the 204 stimulus trajectory, consistent with a transient shoaling response ( **Figure 3B-C** ; **Video S2** ). 

- 205 To compare shoaling strength across development, we defined the shoaling index for each fish as 206 the highest average shoaling score across all 30 s windows. Despite observing a positive shoaling 207 index in each fish, indicating transient shoaling periods during which the fish remained close to 208 the stimulus, shoaling indices did not differ significantly among the 3, 4, and 5 wpf groups for 209 either stimulus condition (Dot condition: 3 wpf to 4 wpf, _p_ -adjusted > 0.99; 3 wpf to 5 wpf, _p_ - 210 adjusted > 0.99; 4 wpf to 5 wpf, _p_ -adjusted > 0.99. Stick condition: 3 wpf to 4 wpf, _p-_ adjusted = 211 0.59; 3 wpf to 5 wpf, _p-_ adjusted = 0.59; 4 wpf to 5 wpf, _p-_ adjusted = 0.19; **Figure 3D, S3A** ). 212 Consistent with this result, linear regression showed no significant relationship between age and 213 shoaling index under either stimulus condition ( **Figure 3, S3B** ). For the moving-dot stimulus, the 214 estimated slope was −0.0152 per week (95% Confidence Interval (CI): −0.0578 to 0.0274; _R²_ = 215 0.018; _p_ = 0.49). For the moving-stick stimulus, the estimated slope was 0.0162 per week (95% 216 Confidence Interval (CI): −0.0129 to 0.0452; _R²_ = 0.042, _p_ = 0.28). Thus, this result indicates that 217 the peak shoaling strength remained stable from 3 wpf to 5 wpf. 

- 218 Given that the peak shoaling index was consistently maintained from 3 wpf to 5 wpf, we next 219 tested whether the proportion of time spent shoaling changed across development. Shoaling 220 percentage was defined as the proportion of the assay occupied by non-overlapping 30 s windows 221 with an average shoaling score greater than 0.3. This threshold, corresponding to a 30% average 222 reduction in fish‑to‑stimulus distance, is used to select 30 s windows that qualify as shoaling events 223 (see Methods). Shoaling percentage did not differ significantly among age groups under either 224 stimulus condition (Dot condition: 3 wpf to 4 wpf, _p_ -adjusted = 0.98; 3 wpf to 5 wpf, _p_ -adjusted 225 > 0.99; 4 wpf to 5 wpf, _p_ -adjusted > 0.99. Stick condition: 3 wpf to 4 wpf, _p_ -adjusted > 0.99; 3 226 wpf to 5 wpf, _p_ -adjusted > 0.99; 4 wpf to 5 wpf, _p_ -adjusted > 0.99; **Figure 3F, S3C** ). This suggests 227 the proportion of time spent shoaling also remained stable from 3 wpf to 5 wpf. 

- 228 Together, these analyses detected transient shoaling responses from 3 to 5 wpf but found no 229 significant age-dependent change in either peak shoaling strength or the proportion of time spent 



<!-- Start of picture text -->
A D .<br>Representative trace of shoaling score Shoaling index across age<br>o 0.5"0 0. 65 LeSTne oFe°<br>; RAL. ge] oe<br>Do 0.0 | iG m\ | | a i | ——= 2 AY f a<br>ee | F<br>2 a<br>3 2 03 i<br>H-0.5 8<br>G «(0.2<br>“1.0 0.1<br>0 100 200 300 400 500 600 700<br>Time (s) 0.0<br>—— Shoalings score- Peak shoaling- period- 3 wpf Age4 wofgroup 5 wpf<br>----- Baseline Shoaling period<br>Fish-stimuli trajectory (full) Effect of age on shoaling index<br>a 720<br>E 2 pega 600 0.5 : : :<br>VERS Wo 480 x i<br>ST) Wier<br>80} | BSC NN a 04 3 :<br>8 FSP ead 3002 5 ‘<br>a ay F 2° ;<br>> --2 NAWwSeyA LAEG 240 S© 02 as r<br>OSS R? = 0.018, p= 0.49<br>3 pao ANG 120 0.1<br>_ 0)<br>3-2-1 0 1 2 3 — Stimulusof 0.0 3 4 5<br>res X position (cm) — Fish F Age (weeks)<br>Fish-stimuli trajectory (shoaling) Shoaling percentage across age<br>2 a 30 30%5 -<br>3<br>“ 25<br>2 2 25% °<br>B14) 270, E 20%<br>S DB<br>2 0 155 2 § eee<br>S 4 | £ B 15% y<br>> \ 40 e 2 e -0e-<br>-2 ‘ ss ) =© 10% —eseo— —e-o— —en—<br>-3 5 Yn 5%<br>: 0 0%<br>“3-2-1 0 1 2 3.<br>X position (cm) ~— StimulusFish "3wpf =Age4 wef group S wof<br><!-- End of picture text -->

- 239 **(B)** Fish and stimulus trajectories for the representative fish shown in (A) over the full 12 min assay. Trajectory color 240 indicates elapsed time; dashed circle indicates the arena boundary ( _radius_ = 3.5 cm). 

- 241 **(C)** Fish and stimulus trajectories during the 30 s peak shoaling window identified in (A). 

- 242 **(D)** Shoaling index across age groups displaying no significant changes in response to the moving-dot stimulus. The 243 shoaling index was defined as the highest average shoaling score across all 30 s windows. Positive values indicate 244 greater fish–stimulus proximity than expected from the randomized baseline. Each point represents one fish. Boxes 245 indicate the median and interquartile range (IQR), and whiskers extend to the most extreme values within 1.5 × IQR. 246 Medians (IQR): 3 wpf, 0.456 (0.385–0.518); 4 wpf, 0.417 (0.373–0.487); 5 wpf, 0.429 (0.343–0.511). n = 11 fish per 247 group. Statistical test results: 3 wpf to 4 wpf, _p_ -adjusted > 0.99; 3 wpf to 5 wpf, _p_ -adjusted > 0.99; 4 wpf to 5 wpf, _p_ - 248 adjusted > 0.99. 

- 249 **(E)** Relationship between age and shoaling index in the moving-dot condition. The line indicates the ordinary least250 squares regression fit, and shading indicates its 95% confidence interval. Slope = −0.0152 per week (95% CI: -0.0578 251 to 0.0274); _R²_ = 0.018; _p_ = 0.49. n = 11 fish per group. 

- 252 **(F)** Shoaling percentage across age groups displaying no significant changes in response to the moving-dot stimulus. 253 Shoaling percentage was defined as the proportion of the assay occupied by 30 s windows with an average shoaling 254 score greater than 0.3. Medians (IQR): 3 wpf, 8.33% (8.33%–16.7%); 4 wpf, 8.33% (4.16%–12.5%); 5 wpf, 8.33% 255 (8.33–12.5%). n = 11 fish per group. Statistical test results: 3 wpf to 4 wpf, _p_ -adjusted = 0.98; 3 wpf to 5 wpf, _p_ - 256 adjusted > 0.99; 4 wpf to 5 wpf, _p_ -adjusted > 0.99. 

#### 257 

### 258 **Social preference for videos of conspecifics increases from 3 to 5 wpf** 

- 259 To demonstrate the second functionality of _SocialiZe_ , we examined how attraction to videos of 260 conspecifics changes across juvenile development (3 to 5 wpf) using a social preference assay. 261 Fish were placed in a two-choice U-shaped arena in which videos of conspecifics were presented 262 on one side, while the opposite side displayed an empty fish tank, allowing attraction to be 263 quantified based on spatial preference during the test period<sup>12</sup> . We defined 2-cm stimulus-proximal 264 regions adjacent to each screen to quantify preference and characterize the dynamics of individual 265 attraction events. 

- 266 Representative trajectories from a 5 wpf fish showed exploration of both arms during habituation 267 and preferential occupancy of the arm displaying the conspecifics video during the test period 268 ( **Figure 4A; Video S3** ). At the population level, occupancy was broadly distributed at 3 wpf, 269 became more concentrated near the conspecifics video at 4 wpf, and was strongly concentrated 270 immediately in front of the stimulus screen at 5 wpf ( **Figure 4B** ). Consistent with this spatial 271 redistribution, preference index increased progressively across development, with significant 272 differences observed between all age groups (3 and 4 wpf, * _p_ = 0.042; 4 and 5 wpf, * _p_ = 0.016; 273 3 and 5 wpf, ** _p_ = 0.0016; **Figure 4C** ). Preference index was not significantly different from zero 274 at 3 wpf ( _p_ = 0.93) or 4 wpf ( _p_ = 0.16), but was significantly greater than zero at 5 wpf (* _p_ = 275 0.012; **Figure 4C** ). Fish also tended to remain closer to the stimulus screen at later developmental 276 stages, with the lowest population-averaged distances and approaching behavior observed at 5 wpf 277 ( **Figure 4D** ). Together, these results indicate that attraction to videos of conspecifics emerges 278 progressively and becomes robust by 5 wpf. 

- 279 We next tested whether this developmental change could be reproduced by a nonsocial moving 280 stimulus lacking the appearance and biological motion of conspecifics. Replacing the videos of 281 conspecifics with videos of moving squares<sup>27</sup> did not produce comparable age-dependent changes. 282 Spatial occupancy remained broadly distributed across the arena ( **Figure S4A,B** ), and neither 

- 283 preference index nor distance from the stimulus changed significantly across age groups (all Holm284 corrected _p_ = 1.00; **Figure S4C,D** ). Thus, the developmental changes observed in response to 285 videos of conspecifics were not reproduced by videos of moving squares. 

- 286 Finally, we examined the dynamics underlying the developmental increase in social attraction by 287 characterizing individual attraction events within the stimulus-proximal region. The number of 288 visits to this region increased significantly with age ( _R²_ = 0.51, _***p_ = 0.00018; **Figure 4E** ), 289 whereas mean visit duration did not change significantly ( _R²_ = 0.036, _p_ = 1.00; **Figure 4F** ). In 290 contrast, the interval between successive visits decreased significantly across development ( _R²_ = 291 0.394, ** _p_ = 0.0050; **Figure 4G** ). None of these visit-based metrics showed a significant 292 relationship with age in the video of moving squares condition ( **Figure S4E–G** ).  These results 293 indicate that the developmental strengthening of social attraction primarily reflects more frequent 294 approaches to the videos of conspecifics rather than longer individual visits, demonstrating how 295 event-based analysis can reveal the behavioral dynamics underlying changes in spatial preference. 



<!-- Start of picture text -->
A Representative trajectories of 5 wpf zebrafish Cc Preference index<br>6 Empt Habituation Fish; ~ pr 300 os = Test Fish; ? 1200 x aPe<br>— oS % pw A = i —s— !<br>V5<br>2 3  &Ns 4 (® }'YAe v Ny) / y 6hes oa o= Cc5 sh\_ ae=—e=<br>3°) 0% EORhoyes z ae———“< LY fo 4 SO,emay ra elLgmie,oy §*300eeF & = —comSwpF= le JS 4 wer3 Swot<br>Position (cm) Position (cm) ge group<br>B Spatial distribution during conspecifics display<br>6 cme:mpty Fenis| commpty ighis caompty retis 01783<br>© 5<br>S4 0.128<br>5 5<br>30 0.06.8<br>a. €Oo<br>00 3 6 9 0 3 6 9 O 3 6 9 0.005<br>Position (cm) Position (cm) Position (cm)<br>D Behavior near the virtual conspecifics<br>—5 Malu) AN ms5 ARN NN SGU, «(ft 02 mS<br>£gt BYio \ f SC,i\ rm gi ie ayeW\ i Y. aN PNA  NM NNi We, 90f Wo? B ooil<br>© 5h lel MATING _L f. AN ar TY AK y Lat 22<br>-SF, 10 hiiNAL Litndma | i 4/UhMi VIAeon ine4 wpfa Vinniea> ( OOTY: "\i hieN 4 DAMA 0° o2\0 05 <82os3<br>$8iRAVANOHA MM aN IhMAMIpaidALAC VEALMGS LeeIht mh UAT GECss EAA Ua sof e270" o¢3 =<br>80° =e)<br>e 2 O* 05 QB<br>So5 WINX Nt / j { AACSNM fp WAAM i 0 ae<br>eT A ial A Ptn \ . - ADNANa ‘ WN)i, mf Beh= n<br>a 05 WAY vw a ~ 6 sa AN al 5 ‘haba "40 4D a tA ON 7 30° n<br>Time during stimulus presentation (min)<br>E Visits F Visit duration G Inter-visit interval<br>275 R?= 0.51, ***p = 0.00018 45) R?=0.036,p=1.00 © @ | eR?=0.39,."p = 0.0050<br>g g e s " ° © a$ |b<br>5) is . 5 .  _<br>< 25 °iv ° e = é DF °, 2 e ry -<br>2 0 %) - = 5 ehd Se 5 0 © ©@-<br>3 wpf 4 wpf 5 wpf 3 wpf 4wpf 5wpf = 3wpf 4 wpf 5 wpf<br><!-- End of picture text -->

- 304 greater occupancy. All heatmaps use the same color scale, with a maximum normalized occupancy of 0.17. Data are 305 shown for fish at 3, 4 and 5 wpf (n = 8, 10 and 8 fish, respectively). The same groups were analyzed in panels C–G. 

- 306 **(C)** Preference index in the conspecifics video condition. Boxes indicate the median and interquartile range (IQR), 307 whiskers extend to 1.5 × IQR, and points represent individual fish. Median preference indices were −0.390, 0.429, 308 and 0.888 at 3, 4, and 5 wpf, respectively. Pairwise comparisons using one-sided Mann–Whitney U tests with Holm 309 correction showed significant differences between 3 and 4 wpf (* _p_ = 0.042), 4 and 5 wpf (* _p_ = 0.016), and 3 and 5 310 wpf (** _p_ = 0.0016). One-sample Wilcoxon signed-rank tests against a preference index of 0 with Holm correction 311 showed no significant preference at 3 wpf ( _p_ = 0.93) or 4 wpf ( _p_ = 0.16), but a significant positive preference at 5 wpf 312 (* _p_ = 0.012). Horizontal brackets indicate between-age comparisons, whereas asterisks above individual boxplots 313 indicate comparisons against a preference index of 0. 

- 314 **(D)** Distance from the stimulus screen (left) and swimming orientation within the stimulus-proximal region (right). 315 Colored traces represent the population mean distance to the stimulus (1 s bins, smoothed with a 20 s moving average), 316 shaded regions indicate ± s.e.m., and thin black lines show individual fish trajectories. The dashed horizontal line 317 denotes the boundary of the 2 cm stimulus-proximal region. Polar histograms show swimming headings measured 318 within this region, where 0° indicates movement toward the stimulus screen and 180° indicates movement away from 319 it. 

- 320 **(E–G)** Linear regression between age and visit dynamics in the conspecifics video condition. Points represent 321 individual fish, black lines indicate ordinary least-squares regression fits, and gray shading denotes the 95% 322 confidence interval of the fitted mean. The number of visits increased with age ( **E** ; _R²_ = 0.51, _***p =_ 0.00018). Mean 323 visit duration did not change significantly ( **F** ; _R²_ = 0.036, _p_ = 1.00); one 3 wpf fish that made no visits was excluded 324 (n = 7 at 3 wpf). Inter-visit interval decreased with age ( **G** ; _R²_ = 0.39, _**p_ = 0.0050); two 3 wpf fish that made fewer 

- 325 than two visits were excluded (n = 6 at 3 wpf). Ordinary least-squares linear regression was used with HC3 326 heteroscedasticity-robust standard errors, and regression p-values were adjusted using the Holm method. 

327 

### 328 **Discussion** 

- 329 _SocialiZe_ was developed to address two persistent challenges in zebrafish social behavior research: 330 balancing experimental control with biologically relevant social cues and improving the temporal 331 resolution of behavioral analysis. By integrating programmable visual stimulation, automated 332 tracking, and flexible analysis within an open-source framework, _SocialiZe_ supports standardized 333 and reproducible investigation of visually driven social behavior across multiple experimental 334 paradigms. Rather than replacing conventional assays using live conspecifics, the platform 335 complements them by allowing specific visual features to be manipulated systematically while 336 maintaining quantitative behavioral readouts. Using this framework, we quantified transient 337 shoaling responses to parametrically controlled visual stimuli and characterized the developmental 338 emergence of social preference across the juvenile period. 

- 339 A key component of the _SocialiZe_ framework is the introduction of temporally resolved behavioral 340 analysis. Zebrafish social behavior can transition between distinct behavioral modes over time<sup>21</sup> , 341 highlighting the importance of considering temporal structure when quantifying social responses. 342 Rather than treating social attraction as a static property averaged across entire sessions, _SocialiZe_ 343 and the downstream data analysis pipeline can identify discrete periods of elevated fish–stimulus 344 proximity. In the shoaling assay, the frame-wise response of a representative fish fluctuated 345 substantially, whereas window-based analysis revealed transient periods during which fish closely 346 followed the moving stimulus. Similar oscillations in the approaching behavior are also observed 347 in the social preference assay. This temporally resolved approach captures behavioral dynamics 348 that may be obscured by session-averaged measurements and provides defined behavioral events 349 that could eventually be aligned with underlying neural activity. 

- 350 The two behavioral paradigms revealed different developmental patterns. Shoaling responses to 351 fish-like motion were detectable at 3 wpf, with no measurable age-dependent increase in either 352 peak shoaling strength or the proportion of time spent shoaling through 5 wpf ( **Figure 3** ), 353 consistent with previous observations that shoaling responses to moving dots begin to saturate by 354 3 wpf<sup>17</sup> . In contrast, attraction to videos of conspecifics increased progressively across the same 355 developmental period ( **Figure 4** ). This increase primarily reflected more frequent visits to the 356 stimulus-proximal region and shorter intervals between visits, rather than longer individual visits. 357 These findings suggest that responses to simplified motion cues and more visually complex 358 conspecific stimuli may follow different developmental trajectories. The two paradigms may 359 capture distinct forms of social behavior: attraction to a group of conspecifics may develop 360 differently from responses to a single individual<sup>28</sup> , while differences in stimulus location and 361 presentation geometry may further influence social responses. Further experiments are needed to 362 determine whether these distinct components of social behavior mature independently and whether 363 they are supported by different underlying neural circuits. 

- 364 The modular architecture of _SocialiZe_ provides a foundation for these extensions. Because 365 stimulus generation, behavioral tracking, and analysis are implemented as separable modules, the 366 platform can be expanded to include more realistic virtual conspecifics and leverage the real-time 367 tracking to enable closed-loop social interactions. This modular design also allows individual 368 components to be adapted as new experimental paradigms and analytical approaches are 369 developed. 

- 370 An important long-term direction is the integration of _SocialiZe_ with closed-loop virtual reality<sup>29</sup> 371 and whole-brain optical neural recording<sup>4,5,30–37</sup> . Juvenile zebrafish provide an attractive model for 372 this next stage of investigation because robust social behaviors emerge while the brain remains 373 sufficiently small and optically accessible for whole-brain calcium imaging<sup>18,38</sup> . The present study 374 demonstrates that programmable visual stimuli are sufficient to evoke and quantify multiple forms 375 of social behavior, providing an experimental foundation upon which simultaneous behavioral and 376 neural recordings can be built. The combination of programmable visual stimulation, temporally 377 resolved behavioral analysis, and future closed-loop virtual reality may provide an attractive 378 framework for linking behavioral events with whole-brain neural activity. 

- 379 More broadly, _SocialiZe_ provides a flexible experimental framework connecting controlled visual 380 stimulation with quantitative analysis of dynamic social behavior. Its open-source design should 381 facilitate adoption and reproducibility. Future integration with closed-loop virtual reality and 382 whole-brain neural recording may enable increasingly precise investigation of how visual social 383 information is transformed into adaptive behavioral decisions. 

- 384 

- 385 **Materials and Methods** 

- 386 **Animals** 

- 387 All zebrafish experiments were carried out under the protocol (AUP 20013079) approved by the 388 University of Toronto Local Animal Care Committee (LACC) and complied with the regulations 389 of the Canadian Council on Animal Care (CCAC). The study was conducted following the 390 ARRIVE guidelines. AB wild-type zebrafish (Danio rerio) obtained from Dr. Vincent Tropepe at 391 the University of Toronto were used. The zebrafish in this study were 3, 4 and 5 wpf and housed 392 in a facility at 28°C with a light cycle between 7:00 AM and 9:00 PM. 

- 393 **Hardware Configuration 1 for Shoaling Assay** 

- 394 The system consists of a water-filled container for housing the subject zebrafish, a transparent 395 glass platform supporting a plastic projection screen, a projector for stimulus presentation, a mirror 396 for redirecting the projected image, a camera for recording behavioral responses, and a computer 397 running the _SocialiZe_ software to control the system. In the shoaling assay, the subject fish is 398 placed in a water-filled watch glass with a radius of 3.5 cm (the arena), which is positioned within 399 a petri dish (radius = 5 cm) filled with water to approximately 1 mm below the edge of the watch 400 glass. A camera (Camera: BFS-U3-23S3M-C USB 3.0 Blackfly® S, Monochrome Camera; Lens: 401 Ricoh FL-CC1614A 2m) is mounted above the arena to capture the behavioral responses of the 402 zebrafish during experiments. Visual stimuli generated by _SocialiZe_ are presented using a projector 403 (Projector: AAXA P8 Smart Mini Projector). The projected image is redirected by a 45° mirror 404 onto the screen positioned beneath the arena. 

- 405 **Shoaling Visual Stimuli** 

- 406 In shoaling experiments, the stimuli used to elicit shoaling behavior were either a dot or a stick 407 stimulus. Under the dot condition, the stimulus appeared as a solid circle with a radius of 1 mm; 408 under the stick condition, it appeared as a solid rectangle with a length of 6 mm and width of 0.8 409 mm. In both conditions, the color of the stimulus was black (#000000 on the RGB scale) with 410 100% opacity (fully opaque). 

- 411 The stimulus trajectory was extracted from a free‑swimming, unstimulated wild‑type 4 wpf 412 zebrafish in an arena with a radius of 3.5 cm. The trajectory was interpolated so that adjacent 413 waypoints were equidistantly spaced at 3.6 mm apart. The stimulus was configured to move to the 414 next waypoint every 0.6 s (1.67 Hz), yielding a consistent movement speed of 6 mm/s ( **Figure** 415 **S2E** )<sup>23</sup> . Under the stick condition, the longer sides of the stick stimuli were always parallel to the 

- 416 tangent of the trajectory, thereby producing a naturalistic conspecific appearance during motion. 417 The total duration of the trajectory was 12 minutes. 

- 418 

### **Shoaling Experiments** 

- 419 Shoaling experiments conducted using the _SocialiZe_ platform follow a trial‑based design 420 consisting of two sequential phases: acclimation and experimentation. At the beginning of each 421 trial, an experimental protocol encoding the experimental conditions and stimulus parameters is 422 generated within _SocialiZe_ and loaded into the system for the subsequent recording session. The 423 subject zebrafish is then introduced into the arena and allowed an acclimation period of 5–15 424 minutes to habituate to the environment. Successful acclimation is defined by spontaneous 425 movement within the arena, assessed by direct observation of the free swimming fish. Fish that 426 remain immobile for 15 minutes are excluded from further analysis. No recordings are acquired 427 during this phase. 

- 428 Once acclimation is achieved, the experimentation phase begins. The stimulus is presented 429 according to the predefined trajectory and parameter settings, with recording initiated 430 simultaneously. The duration of this phase is exactly 12 minutes (720 seconds), matching the 431 length of the stimulus trajectory. Following each recording, an MP4 video file is generated, 432 capturing the zebrafish's behavioral response. 

- 433 

### **Shoaling Data Preprocessing** 

- 434 The recordings generated from shoaling assays are analyzed using tracking algorithms to extract 435 the positions of the fish and the stimulus under dot and stick conditions, respectively. In total, two 436 positional datasets are generated per trial: one containing frame‑wise coordinates of the zebrafish 437 and another containing the coordinates of the stimulus during the experimental phase. 

- 438 Once the positional datasets are generated, a normalization algorithm projects all coordinates onto 439 a circle centered at (0, 0) with a radius of 3.5 units, representing the physical boundary of the arena. 440 The normalized coordinates are used in all downstream analyses. This normalization is performed 

- 441 solely for plotting and visual inspection and does not interfere with the calculation of shoaling 442 score or shoaling index, as both are proportional metrics. 

- 443 **Shoaling Score** 

- 444 A frame-by-frame metric that measures the proportional reduction in fish-to-stimulus distance in 445 each frame, reflecting the strength of shoaling<sup>17</sup> . It is calculated as 

- 446 



- 448 

- 449 where _D shuffled_ is the expected fish-to-stimulus distance in the absence of interaction, obtained by 450 shuffling the positional data of the stimulus across the time axis and calculating the average fish- 

- 451 to-stimulus distance. This procedure was repeated 10 times, and the average across all shuffles was 452 used as the final _D_ baseline. _shuffled_ 

- 453 **Identification of Shoaling Events** 

- 454 The shoaling events are identified as follows: first, rank all 30-second windows within the 455 experiment from highest to lowest average shoaling score, excluding all windows with an average 456 shoaling score below 0.3. This threshold reflects a 30% reduction in average fish‑to‑stimulus 457 distance, indicating proximity. We used 0.3 as an operational threshold, corresponding to an 458 average reduction of at least 30% in fish-to-stimulus distance. Next, non‑overlapping windows are 459 selected based on this ranking, and these windows define the shoaling events performed by the 460 fish. 

- 461 

### **Shoaling Index** 

- 462 A per-fish metric that represents overall shoaling performance. It is calculated by sweeping a 463 30‑second rolling window across the entire experimental duration and averaging the shoaling score 

- 464 within each window. The highest average shoaling score obtained is taken as the shoaling index 465 for that fish. 

- 466 

### **Shoaling Percentage** 

- 467 A per-fish metric that represents the frequency of shoaling behavior, defined as the proportion of 468 time spent shoaling in the experiment. It is calculated as follows: first, compute the total duration 469 of shoaling events by multiplying the length of each shoaling window (30 seconds) by the number 470 of identified shoaling events. Then, divide the total shoaling duration by the total duration of the 471 experiment to obtain the shoaling percentage for that fish. 

- 472 **Hardware Configuration 2 for Preference Assay** 

- 473 The behavioral system consisted of two custom-built U-shaped arenas<sup>12,26</sup> mounted on a transparent 474 acrylic platform, a projector for visual stimulus presentation, infrared illumination, and an 475 overhead camera for behavioral recording. 

- 476 Each arena measured 9.0 × 6.0 cm and was designed using CAD software and fabricated by 3D 477 printing (PETG, Bambu Lab). Transparent 3D-printed projection screens at the end of each arm 478 retained water while allowing visual stimuli to be rear-projected into the arena. 

- 479 Visual stimuli were presented using a Kodak LUMA 150 projector positioned beside the arenas. A 480 red acrylic optical filter restricted projected stimuli to red and black wavelengths to minimize 481 spectral overlap with green GCaMP fluorescence during future two-photon calcium imaging 482 experiments. 

- 483 Behavior was recorded from above using a FLIR Dragonfly S (DR-U3-50Y2M) monochrome 484 camera operating at 30 frames per second. Images were acquired using SpinView v4.3 (Teledyne 485 FLIR). The camera simultaneously recorded both arenas within a 1600 × 1200 pixel image. 

- 486 

### **Preference Experiments** 

- 487 Social preference experiments followed a trial-based design consisting of two sequential phases: 488 habituation and testing. At the beginning of each trial, the experimental condition, stimulus side, 489 and arena assignment were pseudorandomized while maintaining equal numbers of left- and right- 

- 490 side stimulus presentations. Individual fish were then introduced into the behavioral arena. During 

- 491 the habituation phase, both sides of the arena displayed an empty tank for 5 min. Following 

- 492 habituation, the testing phase began. Either a conspecifics video<sup>6,25</sup> or a moving squares video<sup>27</sup> 493 was presented on one side of the arena while the opposite side continued to display the matched 494 empty tank. Behavioral recording was initiated simultaneously and continued for 15 min. 

- 495 

### **Preference Visual Stimuli** 

- 496 The conspecifics stimulus consisted of a video of five freely swimming juvenile zebrafish recorded 497 at 60 frames per second following a 15-min habituation period. Fish were recorded within a 3.5 × 498 2.2 × 2.3 cm chamber and projected at identical physical dimensions to preserve natural retinal 499 image size. Fish were presented with an age-matched conspecifics video<sup>12,28</sup> . Mean body lengths 500 of the projected fish were 5.1 mm, 6.1 mm, and 7.6 mm for the 3, 4, and 5 wpf groups, respectively. 

- 501 Moving square stimuli consisted of five independently moving squares rendered at 60 frames per 502 second. Square sizes ranged from 2.0 to 3.5 mm (mean = 2.8 mm), while movement speeds ranged 503 from 0.20 to 0.55 cm s⁻¹. Squares were rendered over an empty-tank background extracted from 504 the video of conspecifics corresponding to that age group. 

- 505 The control display consisted of an empty tank generated by digitally removing fish from the 506 conspecifics video for that age group. Consequently, stimulus and control displays were matched 507 for tank geometry, illumination, reflections, and background texture. 

- 508 **Preference Data Preprocessing** 

- 509 Fish position was extracted from behavioral recordings using the _SocialiZe_ offline tracking 510 pipeline. All trajectories were visually inspected before downstream analysis. Behavioral analyses 511 were restricted to the 15-min testing period. Trials in which the stimulus was presented on the left 512 side of the arena were mirrored about the arena midline before analysis so that the stimulus was 513 consistently represented on the right. Population occupancy heatmaps, preference index, shortest 514 navigable distance to the stimulus, visit frequency, visit duration, inter-visit interval, and 515 swimming orientation were subsequently calculated using custom Python scripts. 

- 516 **Preference Index** 

- 517 Social preference was quantified using predefined regions of interest extending 2 cm from the 518 stimulus and control screens. The cumulative time spent within each region during the testing 519 period was calculated for every fish. 

- 520 Preference index was computed as: 

- 521 



- 522 where _T_ stimulus and _T_ empty denote the cumulative time spent within the stimulus-proximal and 523 control regions, respectively. 

- 524 

### **Preference Occupancy Heatmaps** 

- 525 Spatial occupancy was calculated from the tracked centroid position of each fish throughout the 526 testing period. Occupancy was normalized independently for each fish before averaging across 527 animals to generate population heatmaps. 

- 528 **Preference Distance to the Stimulus** 

- 529 The shortest navigable distance between the tracked fish centroid and the stimulus screen was 530 calculated for every frame while accounting for the geometry of the U-shaped arena. Distance 531 traces were averaged across fish within each developmental stage, binned into 1-s intervals, and 532 smoothed using a 20-s moving average for visualization. 

- 533 

### **Preference Visit Analysis** 

- 534 A stimulus-proximal region extending 2 cm from the stimulus screen was used to quantify 535 behavioral interactions. A visit was defined as a continuous period during which the tracked 536 centroid remained within this region. 

- 537 For each fish, the number of visits, visit duration, and interval between successive visits were 538 calculated during the testing period. Fish that made no visits were excluded from visit duration 539 analyses, while fish making fewer than two visits were excluded from inter-visit interval analyses. 

- 540 **Preference Heading Analysis** 

- 541 Swimming orientation was calculated from the frame-to-frame displacement of the tracked 542 centroid while the fish occupied the stimulus-proximal region. Heading angles were expressed 543 relative to the stimulus screen, where 0° corresponded to movement toward the stimulus and 180° 

- 544 corresponded to movement away from the stimulus. Heading distributions were visualized using 545 normalized polar histograms. 

- 546 

### **Statistical Analysis** 

- 547 All statistical analyses were performed using custom Python scripts. Pairwise developmental 548 comparisons were performed using one-sided Mann–Whitney U tests with Holm correction for 549 multiple comparisons. In the analysis of shoaling assay result, two-sided Mann–Whitney U tests 550 with Holm correction for multiple comparisons were used. When comparing behavioral measures 551 against chance level, one-sided Wilcoxon signed-rank tests with Holm correction for multiple 552 comparisons were used. Developmental trends were assessed using ordinary least-squares (OLS) 553 linear regression with HC3 heteroscedasticity-robust standard errors. Regression p-values were 554 adjusted for multiple comparisons using the Holm method. Statistical significance was defined as 555 _p_ < 0.05 after correction for multiple comparisons, where applicable. 

- 556 Animals were excluded only when a behavioral metric could not be calculated (e.g., no visits to 557 the stimulus region or fewer than two visits for inter-visit interval analysis). Sample sizes and any 558 metric-specific exclusions are reported in the corresponding figure legends. 

- 559 **Acknowledgments** 

- 560 We thank Christine McCaul and the team at the Bioscience Support Facility (BSF) for their 561 support. We also thank all members of the Lin Lab for their support and helpful discussions. We 562 thank Johannes Larsch for his advice on establishing the shoaling assay. 

- 563 This work was supported by a Brain Canada Future Leader Award and startup funds from the 564 Department of Cell & Systems Biology (CSB) and the Faculty of Arts & Science (FAS) at the 565 University of Toronto. 

- 566 

### **Author contributions** 

- 567 W.G. and J.L. performed the social preference and shoaling behavioral assays, respectively, 568 including raw data collection and analysis. C.Y. and W.G. developed and refined _SocialiZe_ . C.Y., 569 W.G., and J.L. validated _SocialiZe_ . A.M. and C.T. established the shoaling assay and developed 

- 570 the first version of _SocialiZe_ . W.G. established the social preference assay. P.Y.S., H.P., and W.G. 

- 571 developed the online tracking package. A.B. subsequently implemented the stick-stimulus and 

- 572 webcam functionalities. A.M. prepared the initial technical report, and A.B. subsequently prepared 

- 573 an updated version. W.G., J.L., and Q.L. wrote the original draft. All authors reviewed the 

- 574 manuscript. Q.L. conceptualized the study, supervised the project, and acquired funding. 

- 575 **Declaration of Generative AI and AI-Assisted Technologies in the Writing Process** 

- 576 During the preparation of this work, the authors used ChatGPT (GPT-5.5, OpenAI) to assist with 

- 577 language editing and improving readability. After using this tool, the authors reviewed and edited 

- 578 the content as needed and take full responsibility for the content of the published article. 

- 579 **Code and Data availability** 

- 580 All code for building _SocialiZe_ and analyzing data will be made available on GitHub upon 581 publication. All datasets and supporting materials of the current study are available from the 582 corresponding author upon reasonable request. 

- 583 **Declaration of Interests:** The authors declare no competing interests. 



<!-- Start of picture text -->
A Shoaling Stimulus Interface B Preference Stimulus Interface<br><!-- End of picture text -->



<!-- Start of picture text -->
Cc Live Tracking Interface<br><!-- End of picture text -->

# D Offline Tracking Interface 



<!-- Start of picture text -->
A Circular path B Lissajous path<br>33<br>22<br>51 B14<br>Cc Cc<br>& 0 So<br>i i<br>8-4 8-4<br>> ><br>-2 -2<br>-3 -3<br>-3.-2 -1 0 1 2 3 -3.--10 1 2 3<br>X position (cm) X position (cm)<br>Cc Swim Bouts D Variable speed<br>18.0 18.0<br>= 14.4 = 14.4<br>€E<br>=—<br>< 10.8 < 10.8<br>oO—EoO<br>88<br>§ 72 § 72<br>Qa22Qa<br>936 9 36<br>0.0 0.0<br>00 O06 #12 18 24 30 00 06 12 18 24 3.0<br>Time (s) Time (s)<br>E Constant speed F Continuous<br>18.0 18.0<br>a 14.4 a 14.4<br>€E<br>——<br>< 10.8 € 10.8<br>isoO oO=<br>88<br>§<br>[om2272 §Q 72<br>936 9 36<br>0.0 0.0<br>00 O06 12 18 24 30 00 06 12 18 24 3.0<br>Time (s) Time (s)<br><!-- End of picture text -->



<!-- Start of picture text -->
A Shoaling index across age B seEffect of age on shoaling index<br>0.605] aes—_ oe$. ——<TT& 0.6054 ee3 -: .23:<br>[Lass] ess S|<br>x Cc _e x “ $<br>2© 0.4 4. 4,oe © z® 0.4 e: e: s<br>203 203<br>H 0.2 G 0.2 R? = 0.042, p= 0.28<br>0.1 0.1<br>0.0 0.0<br>3 wof 4 wpf 5 wef 3 4 5<br>Age group Age (weeks)<br>C_Shoaling percentage across age<br>30%<br>25% 2<br>oO<br>@<br>=<br>Q520% 1 T4fe<br>a15%<br>2 —eo— « te-we—<br>=8 10% =eo i<br>° 5% 1 L +|<br>0%<br>3 wef 4 wpf 5 wef<br>Age group<br><!-- End of picture text -->



<!-- Start of picture text -->
A Representative trajectories of 5 wpf zebrafish Cc Preference index<br>Habituation Test<br>6 Erp Sq vates 300 Empty Squares 4200 §<br>Sai5- ‘) Was’F200 Bereesow | «| AteBesS|9975eS— ‘a8 IJ - |-<br>WU Wy SRO \\ Ae) 7500 5 a<br>é oeen ie 88) ce<br>°%SSF3. 6 9 0oa3. ll6 9 300 "3 wef. Age4wpt group5 wor<br>Position (cm) Position (cm)<br>B Spatial distribution during squares display<br>6 Empty Supt Squares Empty 2 Wit Squares Empty oer Squares 0.07-  3Oo<br>— Qa<br>5 3<br><4 0.05 8<br>=2 2 0.02.  B=<br>% 3 6 9 0 s 6 9 0 3 6 9 0.00“2 :<br>Position (cm) Position (cm) Position (cm)<br>D= Behavior near the3 wpf virtual squares i °<br>£ 0.4<br>ASSOeWy ANAM bP Aly a Malt Bh INCOeIVICA Nae ARRANLt eee 0 eae<br>2 0 PAR A iAP ee =e ww<br>=> 4 wof 0° 5 2<br>—SATee: TNIA}RTTNy Whe WE CMeVINA AM K\ Ih MAN ntA \ Mt My crnAU} i} : ma Tei RY A 034 Saoo<br>g'°A AW AA A ol ly ant Moe 38<br>80° 52<br>Ee 5 wpf o° 04 5.3<br>23" MA Ye AANA CIMAAI WTA NNR A os 48<br>c "ergFgf \ " at,tAPUA Oa Kw th ch iy SeWy A iah NY Yi i\N 90f sro BEn<br>£ 54h \ \ ane NAN a oo Abu A WY Nn WW 1 OR valu ©<br>) 2 4 6 8 10 12 14 o<br>Time during stimulus presentation (min)<br>E Visits F Visit duration G Inter-visit interval<br>40 _R*= 0.0010, p= 1.00 ® =] * R? = 0.015, p = 1.00 270 e R?=0.050,p= 1.00<br>n . * 5 = .<br>%20| >»ee ne)B10) e. 2 zs© E100)oO ,<br>0 e . S ee . io 0 ¢ @ ody<br>3 wef 4 wpf 5 wpt 3 weft 4 wof 5wpef= 3wpf 4 wpf 5 wpf<br><!-- End of picture text -->

- 641 Warmer colors indicate higher occupancy. All heatmaps share the same color scale (maximum normalized occupancy 642 = 0.071). 

- 643 **(C)** Preference index in the moving<sup>s</sup> quares condition. Boxes indicate the median and interquartile range (IQR), 644 whiskers extend to 1.5 × IQR, and points represent individual fish. No significant differences were observed between 645 age groups (all _p_ = 1.00). 

- 646 **(D)** Mean distance from the stimulus screen (left) and swimming orientation relative to the stimulus (right). Colored 647 traces represent the population mean distance to the stimulus (1 s bins, smoothed with a 20 s moving average), shaded 648 regions indicate ± s.e.m., and thin black lines show individual fish trajectories. The dashed horizontal line denotes the 

- 649 boundary of the 2 cm stimulus region. Polar histograms show swimming headings measured within the stimulus 650 region, where 0° indicates movement toward the stimulus screen and 180° indicates movement away from the stimulus 651 screen. 

- 652 **(E–G)** Linear regression of visit dynamics in the moving squares condition. Each point represents one fish. Black 

- 653 lines indicate ordinary least-squares regression fits and gray shading denotes the 95% confidence interval of the fitted 654 mean. For visit duration and inter-visit interval, one 5 wpf fish was excluded because it did not visit the stimulus 655 region (n = 7). Number of visits (Panel E; _R²_ = 0.0010, _p_ = 1.00), visit duration (Panel F; _R²_ = 0.015, _p_ = 1.00), and 656 inter-visit interval (Panel G; _R²_ = 0.050, _p_ = 1.00) did not change significantly across development. 

### 657 

658 

5 

### 659 **Supplementary Videos** 

- 660 **Video S1. Overview of the** **_SocialiZe_ platform and its main functionalities.** The video demonstrates the graphical 661 user interface and key features of _SocialiZe_ for programmable visual stimulation and behavioral tracking. Shoaling 662 stimuli can be customized in their visual and kinematic properties, and user-defined trajectories can be uploaded. The 663 stimulus window can also be resized and detached to accommodate different experimental setups. Prerecorded videos 664 of conspecifics can be presented for social preference assays. Finally, _SocialiZe_ supports both real-time tracking during 665 recording and offline tracking of prerecorded videos. The video is shown at 2 × playback speed. 

- 666 **Video S2. Representative shoaling behavior in the shoaling assay** . A 30‑second recording of a 5 wpf zebrafish 667 performing shoaling toward a dot stimulus. The trajectories of the stimulus and the fish are also shown in **Figure 3C** . 668 This shoaling period was identified with an average shoaling score of 0.551. The playback speed was 1× (normal 669 speed). 

- 670 **Video S3. Representative behavior in the social preference assay.** The video begins by showing the visual stimuli 671 presented to the fish during the social preference assay, followed by a representative 2-minute recording of a 5 wpf 672 juvenile zebrafish during the social preference assay, beginning immediately after the habituation period. The dashed 673 red line marks the boundary of the empty tank and fish zones. The fish visits both zones but exhibits a clear preference 674 for the fish zone, spending more time near the screen displaying the conspecifics video and approaching it more 675 closely than the empty tank screen. Both the preference stimulus and behavioral video are shown at 1× (normal speed). 

676 

6 

### 677 **References** 

### 678 

- 679 1. Chen, P. & Hong, W. Neural Circuit Mechanisms of Social Behavior. _Neuron_ **98** , 16–30 680 (2018). 

- 681 2. Báez-Mendoza, R., Vázquez, Y., Mastrobattista, E. P. & Williams, Z. M. Neuronal Circuits 

- 682 for Social Decision-Making and Their Clinical Implications. _Front. Neurosci._ **15** , 720294 (2021). 

- 683 3. Zada, D. _et al._ Development of neural circuits for social motion perception in schooling fish. 684 _Curr. Biol._ **34** , 3380-3391.e5 (2024). 

- 685 4. Ahrens, M. B., Orger, M. B., Robson, D. N., Li, J. M. & Keller, P. J. Whole-brain functional 686 imaging at cellular resolution using light-sheet microscopy. _Nature Methods_ **10** , 413–420 (2013). 

- 687 5. Lin, Q. _et al._ Cerebellar Neurodynamics Predict Decision Timing and Outcome on the Single688 Trial Level. _Cell_ **180** , 536-551.e17 (2020). 

- 689 6. Qin, M., Wong, A., Seguin, D. & Gerlai, R. Induction of Social Behavior in Zebrafish: Live 690 Versus Computer Animated Fish as Stimuli. _Zebrafish_ **11** , 185–197 (2014). 

- 691 7. Miller, N. & Gerlai, R. Quantification of shoaling behaviour in zebrafish (Danio rerio). 692 _Behavioural Brain Research_ **184** , 157–166 (2007). 

- 693 8. Gerlai, R. Social behavior of zebrafish: From synthetic images to biological mechanisms of 694 shoaling. _J. Neurosci. Methods_ **234** , 59–65 (2014). 

- 695 9. Kalueff, A. V., Stewart, A. M. & Gerlai, R. Zebrafish as an emerging model for studying 696 complex brain disorders. _Trends in pharmacological sciences_ **35** , 63–75 (2014). 

- 697 10. Stewart, A. M., Braubach, O., Spitsbergen, J., Gerlai, R. & Kalueff, A. V. Zebrafish models 698 for translational neuroscience research: from tank to bedside. _Trends in Neurosciences_ **37** , 264– 699 278 (2014). 

- 700 11. Geng, Y. & Peterson, R. T. The zebrafish subcortical social brain as a model for studying 701 social behavior disorders. _Disease models & mechanisms_ **12** , dmm039446 (2019). 

- 702 12. Dreosti, E., Lopes, G., Kampff, A. R. & Wilson, S. W. Development of social behavior in 703 young zebrafish. _Front. Neural Circuits_ **9** , 39 (2015). 

- 704 13. Gerlach, G. & Lysiak, N. Kin recognition and inbreeding avoidance in zebrafish, Danio rerio, 705 is based on phenotype matching. _Animal behaviour_ **71** , 1371–1377 (2006). 

- 706 14. Stednitz, S. J. _et al._ Forebrain Control of Behaviorally Driven Social Orienting in Zebrafish. 707 _Current biology_ **28** , 2445-2451.e3 (2018). 

1 

- 708 15. Tunbak, H., Vazquez-Prada, M., Ryan, T. M., Kampff, A. R. & Dreosti, E. Whole-brain 709 mapping of socially isolated zebrafish reveals that lonely fish are not loners. _eLife_ **9** , 366 (2020). 

- 710 16. Harpaz, R. _et al._ Collective behavior emerges from genetically controlled simple behavioral 711 motifs in zebrafish. _Sci Adv_ **7** , eabi7460 (2021). 

- 712 17. Larsch, J. & Baier, H. Biological Motion as an Innate Perceptual Mechanism Driving Social 713 Affiliation. _Current biology_ **28** , 3523-3532.e4 (2018). 

- 714 18. Maeyama, K. & Nakayasu, H. Postembryonic Neurogenesis in Zebrafish (Danio rerio) Brain: 715 Presence of Two Different Systems. _Zoological Science_ **17** , 959–966 (2000). 

- 716 19. Saverino, C. & Gerlai, R. The social zebrafish: Behavioral responses to conspecific, 717 heterospecific, and computer animated fish. _Behav. Brain Res._ **191** , 77–87 (2008). 

- 718 20. Stednitz, S. J. _et al._ Coordinated social interaction states revealed by probabilistic modeling 719 of zebrafish behavior. _Curr. Biol._ **35** , 2903-2915.e6 (2025). 

- 720 21. Harpaz, R., Tkačik, G. & Schneidman, E. Discrete modes of social information processing 

- 721 predict individual behavior of fish in a group. _Proceedings of the National Academy of Sciences_ 722 _of the United States of America_ **114** , 10149–10154 (2017). 

- 723 22. Harpaz, R., Nguyen, M. N., Bahl, A. & Engert, F. Precise visuomotor transformations 724 underlying collective behavior in larval zebrafish. _Nat Commun_ **12** , 6578 (2021). 

- 725 23. Kappel, J. M. _et al._ Visual recognition of social signals by a tectothalamic neural circuit. 726 _Nature_ 1–7 (2022) doi:10.1038/s41586-022-04925-5. 

- 727 24. Abaid, N., Bartolini, T., Macrì, S. & Porfiri, M. Zebrafish responds differentially to a robotic 728 fish of varying aspect ratio, tail beat frequency, noise, and color. _Behav. Brain Res._ **233** , 545–553 729 (2012). 

- 730 25. Nunes, A. R. _et al._ Perceptual mechanisms of social affiliation in zebrafish. _Sci Rep-uk_ **10** , 731 3642 (2020). 

- 732 26. Penalva-Tena, A. _et al._ Oxytocin-mediated social preference and socially reinforced reward 733 learning in the miniature fish Danionella cerebrum. _Curr. Biol._ **35** , 363-372.e3 (2025). 

- 734 27. Tsao, J.-Y., Tang, C.-Y., Chen, C.-Y., Yang, C.-T. & Huang, K.-H. Integration of social and 735 depth information during affiliative behavior in zebrafish. _Curr. Biol._ **35** , 3429-3439.e4 (2025). 

- 736 28. Fernandes, Y., Rampersad, M., Jia, J. & Gerlai, R. The effect of the number and size of 737 animated conspecific images on shoaling responses of zebrafish. _Pharmacol. Biochem. Behav._ 738 **139** , 94–102 (2015). 

2 

- 739 29. Huang, K. H. _et al._ A virtual reality system to analyze neural activity and behavior in adult 740 zebrafish. _Nature Methods_ **17** , 343–351 (2020). 

- 741 30. Naumann, E. A. _et al._ From Whole-Brain Data to Functional Circuit Models: The Zebrafish 742 Optomotor Response. _Cell_ **167** , 947-960.e20 (2016). 

- 743 31. Cong, L. _et al._ Rapid whole brain imaging of neural activity in freely behaving larval 744 zebrafish (Danio rerio). _eLife_ **6** , 60 (2017). 

- 745 32. Haesemeyer, M., Robson, D. N., Li, J. M., Schier, A. F. & Engert, F. A Brain-wide Circuit 746 Model of Heat-Evoked Swimming Behavior in Larval Zebrafish. _Neuron_ **98** , 817–831 (2018). 

- 747 33. Marques, J. C., Li, M., Schaak, D., Robson, D. N. & Li, J. M. Internal state dynamics shape 748 brainwide activity and foraging behaviour. _Nature_ **577** , 239–243 (2020). 

- 749 34. Yang, E. _et al._ A brainstem integrator for self-location memory and positional homeostasis in 750 zebrafish. _Cell_ **185** , 5011-5027.e20 (2022). 

- 751 35. Chai, Y. _et al._ All-optical interrogation of brain-wide activity in freely swimming larval 752 zebrafish. _iScience_ **27** , 108385 (2023). 

- 753 36. Wang, Z. _et al._ Voltage imaging of neurons distributed across entire brains of larval 754 zebrafish. _Nat. Methods_ 1–13 (2026) doi:10.1038/s41592-026-03179-7. 

- 755 37. Zhao, S. _et al._ A thalamus–brainstem attractor network drives history-biased decisions. 756 _Nature_ 1–10 (2026) doi:10.1038/s41586-026-10623-3. 

- 757 38. Lin, A. _et al._ Imaging whole-brain activity to understand behaviour. _Nat Rev Phys_ 1–14 758 (2022) doi:10.1038/s42254-022-00430-w. 

- 759 

3 

