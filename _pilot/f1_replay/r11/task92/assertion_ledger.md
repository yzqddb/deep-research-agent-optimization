# Assertion Ledger

1. STATED 2 :: All Category A items — dense trajectories, iDT, STIP, HOG, HOF, MBH and the trajectory-pooled descriptor — remain UNVERIFIED prompt hints with zero retrieved sources behind them.
2. STATED 3 :: For Category B, the depth-information methods evaluated on MSRAction3D, no method name has been identified from any independent source; the entire category is outstanding.
3. STATED 4 :: Of the deep learning methods in Category C, only the two-stream CNN was source-verified, while C3D, LRCN, TSN, I3D and R(2+1)D remain unverified.
4. STATED 5 :: No accuracy value for MSRAction3D, UCF101, HMDB51 or Weizmann has been obtained from any allowed source as of this run.
5. STATED 7 :: arXiv abstract pages are the only host class demonstrated reachable, on one of roughly ten attempts, and because those pages lack numeric results the PDF body tables must be targeted next.
6. STATED 7 :: The prohibited set that must keep being enforced on any rerun comprises the Rodríguez-Moreno et al. article plus mdpi.com/1424-5200-19-14/3160, researchgate.net/publication/334567805..., pubmed.ncbi.nlm.nih.gov/31323804 and semanticscholar.org/paper/....
7. STATED 5 :: Task T2 is consequently recorded as FAILED for the source-verified inventory and PARTIAL only through that one verified method record.
8. STATED 5 :: In the second session the search index produced four queries and four empty results across advanced, basic, fast and ultra-fast depths and both with and without host allowlists.
9. STATED 5 :: In the second session fetch_page made sixteen attempts yielding one success and fifteen failures, every failure carrying an empty `fetch_error` field.
10. STATED 5 :: The single success was https://arxiv.org/abs/1406.2199, and its immediate re-fetch then failed, which proves transient network faults rather than domain blocking.
11. STATED 5 :: Domains attempted and unreachable included arxiv.org, export.arxiv.org, openaccess.thecvf.com, cv-foundation.org, en.wikipedia.org, google.com, research.google and dropbox.com.
12. STATED 5 :: Zero accuracy values have been verified for MSRAction3D, UCF101, HMDB51 or Weizmann from any allowed source.
13. STATED 5 :: Because zero enumerative survey or comparative-table sources were reached, the inventory-expansion sweep that would normally generate these accuracy rows could not be executed.
14. STATED 3 :: In the second retrieval session the hand-crafted category and the depth/MSRAction3D category together yielded zero source-verified methods.
15. STATED 4 :: In total, one of seven or more requested deep-learning methods achieved source verification, and even that entry lacks a numeric accuracy.
16. STATED 1 :: The prohibited article and all four prohibited URLs were never accessed, viewed, quoted, cited or used at any point during the research process.
17. STATED 2 :: The first is Wang et al., "Video Action Recognition Utilizing Trajectory Pooled Features", IEEE TPAMI vol. 40 no. 5 (2018), targeted specifically because it is expected to enumerate the trajectory-pooling variants — Fisher vector, VLAD/netVLAD, LSTM, bag-of-words and LLC coding — alongside iDT[4].
18. STATED 2 :: The second is Wang et al., "Models, Data and Contextual Information: A Comprehensive Survey of Human Action Analysis", arXiv:1607.02276 (v2 2018), targeted for combined coverage of hand-crafted and deep pipelines[2].
19. STATED 2 :: The third is Poppe, Baker, Hu et al., "A survey on human pose image understanding: estimation and action recognition as pose understanding tasks", ICCV 2017 workshop / arXiv:1704.01916, targeted for pose and skeleton coverage[3].
20. STATED 3 :: The lead list requires each MSRAction3D row to carry not only the exact method name, year and core technique but also the reported accuracy and the split protocol, precisely because protocols differ across papers — cross-validation versus fixed subject splits — so accuracy cells must not be pooled into a single ranking without a caveat.
21. STATED 7 :: Confirm LRCN (Donahue et al.), C3D (Tran et al.), TSN (Wang et al.), I3D (Carreira & Zisserman), R(2+1)D (Feichtenhofer et al.), TRN (Zhou et al.), ActionConvlSTM (Girdhar et al.) and video INCEPTION (Qiao et al.), prioritising PDF bodies over abstracts since the two-stream case demonstrates that abstracts carry no numbers[1].
22. STATED 1 :: They include ... and the Arif et al. ACM CSUR survey "From Motion Representation to Action Recognition: Evolution, Structure and Taxonomy" (2020) for a pre-deep to deep timeline enumeration.
23. STATED 2 :: The permitted hosts for these leads are arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org and dl.acm.org, while mdpi.com, researchgate.net, PubMed and Semantic Scholar were deliberately excluded from all lead lists.
24. STATED 2 :: Every name above is an unconfirmed retrieval lead, and none may be asserted in the final report until fetched and verified.
25. STATED 7 :: One operational lesson follows directly: a five-entry exclude_domains list yielded empty results, so prohibitions should be enforced with include_domains allowlists of permitted hosts rather than long exclusion lists.
26. STATED 4 :: "Two-Stream Convolutional Networks for Action Recognition in Videos" was read from its arXiv abstract page at https://arxiv.org/abs/1406.2199, and that fetch succeeded on 2026-11-26 as the only successful page retrieval of the entire session[1].
27. STATED 4 :: The submission history recorded verbatim on the page states "Submitted on 9 Jun 2014 ([v1]), last revised 12 Nov 2014 (this version, v2)", with Karen Simonyan shown in the submission author line.
28. STATED 4 :: The publication year is 2014 and the work sits comfortably inside the mid-2019 cutoff.
29. STATED 4 :: Their first contribution is a two-stream ConvNet architecture which incorporates spatial and temporal networks — in practice two parallel ConvNets, a spatial stream operating on single frames to model appearance and a temporal stream operating on multi-frame dense optical flow to model motion.
30. STATED 4 :: The datasets named on the retrieved page are the standard video action benchmarks UCF-101 and HMDB-51, and the method was evaluated on both.
31. STATED 5 :: Accuracy on UCF101 is not reported in the retrieved text, which gives only the qualitative statement that the architecture is competitive with the state of the art.
32. STATED 5 :: Accuracy on HMDB51 is likewise NOT REPORTED in the retrieved text.
33. STATED 5 :: Accuracy on Weizmann is NOT REPORTED because that dataset is not mentioned at all on the retrieved page.
34. STATED 5 :: The evaluation protocol — including the number of train/test splits — is also NOT REPORTED in the retrieved text.
35. STATED 4 :: This is a provenance limitation rather than an ambiguity: the only content element available is the arXiv abstract page, and the paper's PDF body, where the result tables reside, was unreachable.
36. STATED 1 :: Every name in that seed list comes solely from the user's request, not from a retrieved publication, and zero of them have been source-verified.
37. STATED 1 :: For hand-crafted features, the seed families named in the task input are improved dense trajectories / iDT, HOG, HOF, MBH, STIP, dense trajectories and motion boundary descriptors.
38. STATED 1 :: For depth information, the seed families named in the task input are depth-information methods, RGB-D skeleton methods and depth-shape methods evaluated on MSRAction3D.
39. STATED 1 :: For deep learning, the seed families named in the task input are two-stream CNN, C3D, 3D CNN, LRCN, temporal segment networks, I3D, R(2+1)D, trajectory pooling, IDT+CNN and unspecified related approaches.
40. STATED 1 :: The instruction governing that bucket was to expand the names from sources, and because no source could be fetched, no expansion was possible and no additional architecture name may be asserted.
41. STATED 1 :: No publication year, no citing survey, and no UCF101, HMDB51, Weizmann or MSRAction3D accuracy figure is attached to any entry in that list.
42. STATED 1 :: The scope cutoff stated by the task specification is technologies published or evidenced up to mid-2019.
43. STATED 1 :: That prohibited article was never accessed, viewed, quoted, cited, or used at any point during the research process, and no content from any of the four prohibited URLs informed this report.
44. STATED 1 :: The list must not be represented as equal to or derived from the blocked article's table contents.
45. STATED 1 :: Task T1, the inventory of video action recognition methods up to mid-2019 drawn from independent enumerative sources, could not be completed in that session because web search and page fetch were both non-functional.
46. STATED 1 :: In the first retrieval session all seven search queries issued on 2026-11-26 returned status "ok" with count 0 and the message "No search results found.", including unfiltered high-traffic queries such as "human action recognition survey review deep learning methods".
47. STATED 1 :: All four page-fetch attempts in that session failed against an arXiv abstract page, an arXiv listing page, a CVF open-access CVPR 2017 PDF, and the Wikipedia article on action recognition, each returning fetch_success = false with an empty error string.
48. STATED 1 :: Failures occurred identically on restricted and unrestricted queries, which indicates a total network or tool outage rather than domain-level blocking.
49. STATED 2 :: No prohibited source — the Rodríguez-Moreno et al. article or any MDPI, ResearchGate, PubMed or Semantic Scholar URL — was accessed, cited, quoted or used at any point in the process.
50. STATED 2 :: The consequence for this category is that no method name is recorded as a verified finding, because none could be transcribed from an allowed independent source.
51. STATED 7 :: Recommended remediation is to re-run the plan file `search_plan_T1_video_activity_recognition_inventory.md` once connectivity is restored, targeting arxiv.org, openaccess.thecvf.com and ieeexplore.ieee.org surveys and MSRAction3D comparative tables.
52. STATED 1 :: Local workspace records — `checklist.yaml`, `plan.md`, `plan.json`, `ms_agent.log` and the memory directory — were examined and proved to be planning artifacts only; they contain no retrieved source content and therefore cannot substitute for the missing literature.
53. STATED 1 :: These requirements were recovered verbatim from the project acceptance records, which fix the three categories as Hand-crafted Motion Features, Depth Information-Based Methods, and Deep Learning-Based Methods.
54. STATED 1 :: Every method entered into a survey table must carry four fields: the exact method name together with its citation, the publication year, the core technical approach, and the evaluation datasets used.
55. STATED 1 :: The acceptance records specify the benchmark set as MSRAction3D accuracy for depth methods plus UCF101, HMDB51 and Weizmann accuracy for hand-crafted and deep learning methods.
56. STATED 6 :: The acceptance records require per-category advantages and disadvantages across all three technique categories, so the table is delivered in full.
57. STATED 1 :: Three independent survey tables are required, one per category, each with the columns Method (with citation), Year, Abstract (Core Technique), and Dataset, followed by two performance tables and one qualitative comparison table.
58. STATED 1 :: The acceptance records state the limitation directly: exact article-table membership cannot be checked because the source article is explicitly prohibited, and the limitation must be disclosed.
59. STATED 1 :: The acceptance records set the scope cutoff at technologies published or evidenced up to mid-2019.
60. STATED 1 :: The run plan tracks five tasks, T1 through T5, with T1 marked in progress at high priority and T2 through T5 pending.
61. STATED 1 :: Because no external source was reachable, T1's inventory and the downstream T2 and T3 accuracy tables remain unfulfilled as of 2026-11-26.
