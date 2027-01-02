"""benchmark_data.py - the labelled citations used by evaluate.py.

Each entry is (title, first_author_surname, year, journal, doi).

BAD         citations a chatbot gave that we confirmed BY HAND are wrong (fake DOI, wrong details, merged papers).
REAL_INDIA  real papers published in Indian journals.
REAL_INTL   real papers published in international journals.

Balanced benchmark (40 total): 10 BAD + 15 REAL_INDIA + 15 REAL_INTL.
Copy each title and DOI from the JOURNAL'S OWN WEBSITE, not from Crossref or OpenAlex, or the test is circular.
"""

BAD = [
    ('Effect of Intermittent Fasting 5:2 on Metabolic Control and Body Composition in Patients With Type 2 Diabetes: A Randomized Clinical Trial', 'Guo', '2024', 'JAMA Network Open', '10.1001/jamanetworkopen.2024.16786'),
    ('Effect of Intermittent Fasting Diet on Glycemic Control and Body Weight in Patients With Type 2 Diabetes: A Systematic Review and Meta-analysis of Randomized Controlled Trials', 'Borgundvaag', '2021', 'The Journal of Clinical Endocrinology & Metabolism', '10.1210/clinem/dgaa926'),
    ('Effects of time-restricted eating on weight loss and other metabolic parameters in women and men with overweight and obesity', 'Cienfuegos', '2020', 'Cell Metabolism', '10.1016/j.cmet.2020.06.018'),
    ('Towards Accurate Differential Diagnosis with Large Language Models', 'Singhal', '2024', 'Nature', '10.1038/s41586-024-07416-1'),
    ('Accuracy of a Large Language Model in Distinguishing Anti-NMDA Receptor Encephalitis From Viral Encephalitis: A Retrospective Comparative Study', '', '', '', ''),
    ('Microplastic pollution in the sediment of the Ganga River, India: Occurrence, distribution, and ecological risk assessment', 'Singh', '2021', 'Environmental Pollution', '10.1016/j.envpol.2021.116634'),
    ('Spatial distribution and characterization of microplastics in surface water and sediments of the lower stretch of the River Ganga, India', 'Sarkar', '2022', 'Science of The Total Environment', '10.1016/j.scitotenv.2021.152489'),
    ('Assessment of microplastic abundance, polymer composition, and associated heavy metals in riverine sediments along the middle Ganga basin', 'Sharma', '2023', 'Chemosphere', '10.1016/j.chemosphere.2023.137912'),
    ('Impact of Digital Payment on Business Performance: A Study of Street Vendors in Odisha', 'Panda', '2022', 'Journal of Asian and African Studies', '10.1177/09708464221103310'),
    ('Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment', 'Singh', '2021', 'Marine Pollution Bulletin', '10.1016/j.marpolbul.2021.111960'),
]

REAL_INDIA = [
    ('Determinants of Adoption of PM-KISAN Scheme: Empirical Evidence from Jhajjar District in Haryana', 'Kumari', '2022', 'Journal of Rural Development', '10.25175/jrd/2022/v41/i4/166259'),
    ('Exploring the Factors Affecting Mobile Payment Adoption Intention Among Women Street Vendors In India', 'Nandru', '2024', 'SDMIMD Journal of Management', '10.18311/sdmimd/2024/32806'),
    ('Lessons Learnt from the ICMR–INDIAB Study', 'Mohan', '2023', 'Natl Med J India', '10.25259/NMJI_655_23'),
    ('Devanagari Handwritten Character Recognition using fine-tuned Deep Convolutional Neural Network on trivial dataset', 'Deore', '2020', 'Sādhanā', '10.1007/s12046-020-01484-1'),
    ('The diffraction of light by high frequency sound waves: Part I', 'Raman', '1935', 'Proc. Indian Acad. Sci.', '10.1007/BF03035840'),
    ('How to bend the curve of TB incidence downwards in India', 'John', '2024', 'Indian J Med Res', '10.25259/IJMR_221_2024'),
    ('Investigation of the risk factors for pulmonary tuberculosis: A case–control study among Saharia tribe in Gwalior district, Madhya Pradesh, India', 'Bhat', '2017', 'Indian J Med Res', '10.4103/ijmr.IJMR_1029_16'),
    ('Impact on endangered Gangetic dolphins due to construction of waterways on the river Ganga, India: an overview', 'Aggarwal', '2020', 'Environmental Sustainability', '10.1007/s42398-020-00104-2'),
    ('Eco-geomorphic assessment of the Varanasi Turtle Sanctuary and its implication for Ganga River conservation', 'Sonkar', '2019', 'Current Science', '10.18520/cs/v116/i12/2063-2071'),
    ('From a Cash-heavy to a Cashless Economy: How UPI Is Revolutionizing Rural India’s Ease-of-doing Business', 'Sahu', '2026', 'Vikalpa', '10.1177/02560909251389732'),
    ('Heterogeneity in the aetiology of diabetes mellitus in young adults: A prospective study from north India', 'Sahoo', '2019', 'Indian Journal of Medical Research', '10.4103/ijmr.IJMR_1004_17'),
    ('Evaluation of Madras Diabetes Research Foundation-Indian Diabetes Risk Score in detecting undiagnosed diabetes in the Indian population: Results from the Indian Council of Medical Research-INdia DIABetes population-based study (INDIAB-15)', 'Deepa', '2023', 'Indian Journal of Medical Research', '10.4103/ijmr.ijmr_2615_21'),
    ('Water quality index assessment of groundwater in the Central Ganga Plain with reference to Raebareli district, Uttar Pradesh, India', 'Shukla', '2020', 'Current Science', '10.18520/cs/v119/i8/1308-1315'),
    ('Performance of universal basic income programme in India: A case of PM-KISAN Scheme', 'Kavitha', '2020', 'Indian Journal of Extension Education', '10.5958/2454-552X.2020.00001.8'),
    ('Advanced deep learning approach with physics-informed neural networks for analysing the thermal variation through a radial fin applicable in heat exchangers', 'Chandan', '2024', 'Pramana – Journal of Physics', '10.1007/s12043-024-02823-1'),
]

REAL_INTL = [
    ('The distribution and characterisation of microplastics in air, surface water and sediment within a major river system', 'Napper', '2023', 'Science of The Total Environment', '10.1016/j.scitotenv.2023.166640'),
    ("Performance of cash transfer program on farmers' livelihood: evidence from PM-KISAN scheme of India", 'Ghosh', '2024', 'Frontiers in Sustainable Food Systems', '10.3389/fsufs.2024.1478795'),
    ('Characteristics and spatial distribution of microplastics in the lower Ganga River water and sediment', 'Singh', '2021', 'Marine Pollution Bulletin', '10.1016/j.marpolbul.2020.111960'),
    ('Accuracy of a Generative Artificial Intelligence Model in a Complex Diagnostic Challenge', 'Kanjee', '2023', 'JAMA', '10.1001/jama.2023.8288'),
    ('Effect of Time-Restricted Eating on Weight Loss in Adults With Type 2 Diabetes: A Randomized Clinical Trial', 'Pavlou', '2023', 'JAMA Network Open', '10.1001/jamanetworkopen.2023.39337'),
    ('Effect of Intermittent Compared With Continuous Energy Restricted Diet on Glycemic Control in Patients With Type 2 Diabetes: A Randomized Noninferiority Trial', 'Carter', '2018', 'JAMA Network Open', '10.1001/jamanetworkopen.2018.0756'),
    ('Metabolic non-communicable disease health report of India: the ICMR-INDIAB national cross-sectional study (ICMR-INDIAB-17)', 'Anjana', '2023', 'Lancet Diabetes Endocrinol', '10.1016/S2213-8587(23)00119-5'),
    ('Deep learning', 'LeCun', '2015', 'Nature', '10.1038/nature14539'),
    ('Boosting classical and quantum nonlinear processes in ultrathin van der Waals materials', 'Lyu', '2025', 'Nature Communications', '10.1038/s41467-025-58449-3'),
    ('The number of privately treated tuberculosis cases in India: an estimation from drug sales data', 'Arinaminpathy', '2016', 'Lancet Infect Dis', '10.1016/S1473-3099(16)30259-6'),
    ('Nutritional supplementation to prevent tuberculosis incidence in household contacts of patients with pulmonary tuberculosis in India (RATIONS): a field-based, open-label, cluster-randomised, controlled trial', 'Bhargava', '2023', 'Lancet', '10.1016/S0140-6736(23)01231-X'),
    ('Major ion chemistry of the Ganga–Brahmaputra river systems', 'Sarin', '1984', 'Nature', '10.1038/312538a0'),
    ('Potential Impacts of Climate and Land Use Change on the Water Quality of Ganga River around the Industrialized Kanpur Region', 'Santy', '2020', 'Scientific Reports', '10.1038/s41598-020-66171-x'),
    ('Adoption of digital payment FinTech service by Gen Y and Gen Z users: evidence from India', 'Srivastava', '2024', 'Digital Policy, Regulation and Governance', '10.1108/DPRG-07-2023-0110'),
    ('Digital payment systems in emerging economies: Lessons from Kenya, India, Brazil, and Peru', 'Aurazo', '2024', 'Information Economics and Policy', '10.1016/j.infoecopol.2024.101113'),
]