# Evaluation results
Model: qwen2.5:7b

**Passed:** 17/22 (77%)  
**Correct route:** 22/22 (100%)

| # | Query | Expected route | Result | Issues | Seconds |
|---|---|---|---|---|---|
| 1 | What did Catalyst Crew Technologies Corp announce in their 8-K filing? | lookup | PASS | - | 150.6 |
| 2 | What AI risks does Artificial Intelligence Technology Solutions Inc disclose in their filings? | lookup | PASS | - | 21.2 |
| 3 | What did Hoth Therapeutics disclose in their 8-K? | lookup | PASS | - | 28.9 |
| 4 | What investment strategy does Global X Funds describe? | lookup | PASS | - | 38.7 |
| 5 | What did Eightco Holdings Inc report in their filing? | lookup | PASS | - | 30.4 |
| 6 | wut did hoth therapeutics say in their 8-K filing | lookup | PASS | - | 21.3 |
| 7 | What blockchain risks does Bank of America disclose? | lookup | PASS | - | 11.2 |
| 8 | What did Microsoft report about AI? | lookup | PASS | - | 4.3 |
| 9 | Write a new AI risk disclosure section for a fintech company | draft_new | PASS | - | 70.2 |
| 10 | Draft a new AI governance risk disclosure for a healthcare technology company | draft_new | PASS | - | 63.8 |
| 11 | Create a fresh disclosure section about AI-related cybersecurity risks | draft_new | FAIL | 1 sentence(s) say the company "may" use AI. If it already does, say so as fact. First one: "[Your Company] may purchase [describe AI cybersecurity services] from third-party providers." | 81.7 |
| 12 | Write a forward-looking statements section about our company's AI plans | draft_new | PASS | - | 29.1 |
| 13 | I want to create fresh AI disclosure text for a healthcare startup | draft_new | FAIL | Assumed fact, confirm or replace: "[Your Company] uses AI for diagnostic support."<br>Assumed fact, confirm or replace: "[Your Company] uses AI algorithms to assist in the diagnosis of medical conditions based on patient data."<br>Assumed fact, confirm or replace: "[Your Company] collects and processes sensitive patient data to provide diagnostic support."<br>Assumed fact, confirm or replace: "[Your Company] operates in a highly regulated industry, and the use of AI in medical diagnostics is subject to stringent regulations."<br>1 sentence(s) say the company "may" use AI. If it already does, say so as fact. First one: "[Your Company] may rely on third-party AI suppliers for certain components of its diagnostic support systems." | 64.0 |
| 14 | Rewrite Bank of America's AI risk section for my company | draft_adapt | PASS | - | 49.1 |
| 15 | Adapt Royal Bank of Canada's AI disclosure language for my own company | draft_adapt | FAIL | Assumed fact, confirm or replace: "[Your Company] collects and processes sensitive data using AI."<br>1 sentence(s) say the company "may" use AI. If it already does, say so as fact. First one: "[Your Company] may rely on third-party providers for AI services." | 40.0 |
| 16 | Base a new disclosure on NOCERA INC's filing language | draft_adapt | FAIL | 1 sentence(s) say the company "may" use AI. If it already does, say so as fact. First one: "[Your Company] may use the LOI as a basis for further negotiations and potential formal agreements."<br>no section title | 70.1 |
| 17 | Adapt Catalyst Crew's AI disclosure for us | draft_adapt | FAIL | Amounts or dates copied from the source: $0.0001. | 96.3 |
| 18 | Compare Artificial Intelligence Technology Solutions Inc's AI disclosure against Bank of America and tell me what's missing | compare | PASS | - | 6.5 |
| 19 | Compare Bank of America's AI disclosure against Royal Bank of Canada and identify gaps | compare | PASS | - | 5.3 |
| 20 | Compare Cuentas Inc's disclosure to Eva Live Inc and tell me what's missing | compare | PASS | - | 7.5 |
| 21 | How does Eightco Holdings Inc's AI disclosure differ from Cuentas Inc's? | compare | PASS | - | 67.5 |
| 22 | What does Catalyst Crew disclose that Hoth is missing? | compare | PASS | - | 114.1 |

## Full answers

### 1. What did Catalyst Crew Technologies Corp announce in their 8-K filing?
*PASS*

Catalyst Crew Technologies Corp announced the completion of the acquisition of certain assets from Kevin Rodan Levy, including intellectual property related to an artificial intelligence-enabled healthcare analytics system and a technology-enabled medical services platform [4]. The company also disclosed that as a result of this transaction, it has transitioned from its prior business focus to operate as a digital health technology company [1, 2].

Sources:
- [4] Catalyst Crew Technologies Corp | 8-K | event 2026-02-17 (023_Catalyst_Crew_Technologies_Corp._Form_8-K_cctc_8k.pdf)

### 2. What AI risks does Artificial Intelligence Technology Solutions Inc disclose in their filings?
*PASS*

Not found in the indexed filings.

### 3. What did Hoth Therapeutics disclose in their 8-K?
*PASS*

Hoth Therapeutics disclosed the entry into two exclusive license agreements with Virginia Commonwealth University Intellectual Property Foundation [1]. These agreements were made through Rocket One Inc., a newly formed subsidiary of Hoth Therapeutics [4].

Sources:
- [1] Hoth Therapeutics Inc | 8-K | event 2026-05-15 (027_Hoth_Therapeutics_Inc._Form_8-K_ea0291837-8k_hoth.pdf)
- [4] Hoth Therapeutics Inc | 8-K | event 2026-05-15 (027_Hoth_Therapeutics_Inc._Form_8-K_ea0291837-8k_hoth.pdf)

### 4. What investment strategy does Global X Funds describe?
*PASS*

Global X Funds revised its investment strategy to focus on companies involved in the development of robotics and/or artificial intelligence, including industrial robotics and automation, non-industrial robots, humanoid technology, artificial intelligence, and unmanned vehicles [3]. The eligible universe includes the most liquid and investable companies in developed markets and China, subject to standard market capitalization and liquidity criteria [4]. The previous strategies related to the second through the sixth paragraphs in the "PRINCIPAL INVESTMENT STRATEGIES" section have been deleted [2].

Sources:
- [2] Global X Funds | 497 | filed 2026-03-05 (001_Global_X_Funds_Form_497_ck0001432353-20260305.pdf)
- [3] Global X Funds | 497 | filed 2026-03-05 (001_Global_X_Funds_Form_497_ck0001432353-20260305.pdf)
- [4] Global X Funds | 497 | filed 2026-03-05 (001_Global_X_Funds_Form_497_ck0001432353-20260305.pdf)

### 5. What did Eightco Holdings Inc report in their filing?
*PASS*

Eightco Holdings Inc reported an additional strategic investment of approximately $42.0 million in OpenAI through an indirect wholly-owned subsidiary. This investment, combined with a previous $50.0 million investment, brings their total strategic investment in OpenAI to more than $90 million [4].

Sources:
- [4] Eightco Holdings Inc | 8-K | event 2026-03-20 (100_Eightco_Holdings_Inc._Form_8-K_form8-k.pdf)

### 6. wut did hoth therapeutics say in their 8-K filing
*PASS*

Hoth Therapeutics, Inc. filed an 8-K report on May 15, 2026, disclosing the entry into two exclusive license agreements with Virginia Commonwealth University Intellectual Property Foundation [1]. The report does not contain any specific statements from Hoth Therapeutics regarding their own operations or announcements [1].

Sources:
- [1] Hoth Therapeutics Inc | 8-K | event 2026-05-15 (027_Hoth_Therapeutics_Inc._Form_8-K_ea0291837-8k_hoth.pdf)

### 7. What blockchain risks does Bank of America disclose?
*PASS*

Not found in the indexed filings.

### 8. What did Microsoft report about AI?
*PASS*

Microsoft: no filings in this index. Indexed companies: Artificial Intelligence Technology Solutions Inc, BANK OF AMERICA CORP DE, BANK OF MONTREAL CAN, Catalyst Crew Technologies Corp, Cuentas Inc, EXCHANGE TRADED CONCEPTS TRUST, Eightco Holdings Inc, Eva Live Inc, Global X Funds, Hoth Therapeutics Inc, Krane Shares Trust, NOCERA INC, ROYAL BANK OF CANADA, Tidal Trust III.

### 9. Write a new AI risk disclosure section for a fintech company
*PASS*

### Risks Related to Our Use of Artificial Intelligence

**Our use of AI may lead to cybersecurity breaches.**
[Your Company] uses AI for [describe AI use] and relies on [AI system name] to process sensitive financial data. A cybersecurity breach could result in unauthorized access to customer data, leading to potential financial losses, legal liabilities, and reputational damage.

**We may face regulatory scrutiny over our AI applications.**
[Your Company] uses AI for [describe AI use]. Regulatory bodies may scrutinize our AI applications, particularly if they involve [specific activity, e.g., credit scoring]. Non-compliance could lead to fines, operational disruptions, and damage to our reputation.

**Our use of AI may result in errors or biases.**
[Your Company] uses AI for [describe AI use]. While our AI systems are designed to minimize errors, they may still produce inaccurate or biased results. Such errors could lead to incorrect financial decisions, customer dissatisfaction, and legal challenges.

**We may experience disruptions due to AI supplier performance.**
[Your Company] obtains [describe AI services] from [name of supplier]. The performance of our AI supplier could be affected by various factors, including technical issues, changes in service terms, or supply chain disruptions. These disruptions could impact our operations, increase our costs, and affect our ability to meet customer needs.

**Our AI systems may not adapt to changing market conditions.**
[Your Company] uses AI for [describe AI use]. Our AI systems are designed to operate within certain parameters, but market conditions may change rapidly. If our AI systems fail to adapt, it could lead to suboptimal performance, increased risk, and potential financial losses.

### 10. Draft a new AI governance risk disclosure for a healthcare technology company
*PASS*

### Risks Related to Our Use of Artificial Intelligence

**Our use of AI may compromise patient data privacy.**
[Your Company] uses AI for [describe AI use] in healthcare. If these systems fail to adequately protect patient data, there could be breaches leading to legal liabilities, regulatory penalties, and reputational harm. Patients might lose trust, and our business operations could be disrupted.

**We may face regulatory scrutiny over AI decision-making.**
[Your Company] uses AI to [describe AI use]. The healthcare industry is highly regulated, and AI systems must comply with various laws and standards. Non-compliance could result in fines, legal actions, and operational disruptions, potentially harming our financial performance and reputation.

**We may be affected by changes in AI regulations.**
[Your Company] uses AI for [describe AI use]. Regulatory landscapes are constantly evolving, and changes could impact our operations, increase compliance costs, or restrict our ability to innovate. These changes could also affect the accuracy and reliability of our AI systems, impacting patient outcomes and our business.

**We may be impacted by AI system failures.**
[Your Company] uses AI to [describe AI use]. System failures could lead to misdiagnoses, delayed treatments, and other medical errors, which could result in legal actions, regulatory penalties, and reputational damage. These failures could also disrupt our operations and lead to financial losses.

**We may face challenges in ensuring AI transparency and explainability.**
[Your Company] uses AI for [describe AI use]. Ensuring that AI decisions are transparent and explainable is crucial in healthcare. If we cannot provide clear explanations for AI-driven decisions, patients and healthcare providers may question the reliability of our systems, leading to decreased trust and potential legal challenges.

### 11. Create a fresh disclosure section about AI-related cybersecurity risks
*FAIL*

### Risks Related to Our Use of Artificial Intelligence in Cybersecurity

**Our use of AI in cybersecurity may expose us to heightened cybersecurity risks.**
[Your Company] uses AI for [describe AI use in cybersecurity]. While AI can enhance our detection and response capabilities, it also introduces new vulnerabilities. If an attacker gains unauthorized access to our AI systems, they could exploit them to evade detection, steal sensitive information, or disrupt our operations. Such an incident could lead to significant financial losses, regulatory penalties, and reputational damage.

**We may face increased regulatory scrutiny and compliance costs due to AI cybersecurity risks.**
[Your Company] must comply with various cybersecurity regulations. The use of AI in our cybersecurity measures could attract more rigorous regulatory oversight, particularly if there are concerns about data privacy, bias, or the integrity of our AI systems. Non-compliance could result in substantial fines, legal actions, and the need to invest in additional compliance measures, thereby impacting our financial performance.

**Our reliance on third-party AI cybersecurity solutions may introduce additional risks.**
[Your Company] may purchase [describe AI cybersecurity services] from third-party providers. These suppliers could be targets for cyberattacks, leading to breaches of our data or systems. Moreover, if the supplier's AI systems fail or are compromised, it could disrupt our own cybersecurity operations, leading to service interruptions and potential data breaches. Such disruptions could severely impact our business continuity and customer trust.

**We may experience operational disruptions due to AI cybersecurity system failures.**
[Your Company] depends on AI systems for [describe AI use in cybersecurity]. If these systems fail or are compromised, it could result in operational disruptions, including service outages, data breaches, and loss of customer confidence. Such disruptions could lead to financial losses, legal liabilities, and damage to our reputation, which could have a material adverse effect on our business, financial condition, and results of operations.

**We may incur significant costs to address AI cybersecurity risks and incidents.**
[Your Company] must invest in measures to mitigate AI cybersecurity risks, including developing robust security protocols, training employees, and testing our systems. Additionally, in the event of a cybersecurity incident, we may incur substantial costs related to incident response, remediation, legal fees, and potential settlements or fines. These costs could have a material adverse effect on our financial condition and results of operations.

Check before use:
- 1 sentence(s) say the company "may" use AI. If it already does, say so as fact. First one: "[Your Company] may purchase [describe AI cybersecurity services] from third-party providers."

### 12. Write a forward-looking statements section about our company's AI plans
*PASS*

### Forward-Looking Statements

[Your Company] may develop and implement new AI technologies to enhance its operations and customer experience. [Your Company] may invest in AI research and development to stay competitive in its market. [Your Company] may enter into agreements with third-party AI providers to access advanced AI services. [Your Company] may spend a significant amount of resources on AI initiatives, including hiring additional personnel with AI expertise and purchasing necessary hardware and software. [Your Company] may also explore partnerships with other companies to leverage their AI capabilities. These forward-looking statements involve risks and uncertainties, and [Your Company] cannot predict the outcomes or the exact timing of these developments. [Your Company] may not achieve the intended benefits or may face unforeseen challenges, which could impact its financial condition, results of operations, and reputation.

### 13. I want to create fresh AI disclosure text for a healthcare startup
*FAIL*

### Risks Related to Our Use of Artificial Intelligence

**[Your Company] uses AI for diagnostic support.**
[Your Company] uses AI algorithms to assist in the diagnosis of medical conditions based on patient data. The accuracy and reliability of these algorithms are critical to the effectiveness of our services. If the algorithms produce inaccurate results, it could lead to misdiagnoses, which could result in patient harm, legal liability, and damage to our reputation.

**[Your Company] may be impacted by data privacy concerns.**
[Your Company] collects and processes sensitive patient data to provide diagnostic support. Breaches in data security could expose patient information, leading to potential legal actions, regulatory fines, and loss of patient trust. Such incidents could also result in increased costs for data security measures and could significantly impact our operations and financial performance.

**[Your Company] may face regulatory challenges.**
[Your Company] operates in a highly regulated industry, and the use of AI in medical diagnostics is subject to stringent regulations. Non-compliance with these regulations could result in fines, legal action, and operational disruptions. These challenges could also delay the deployment of new AI tools and limit our ability to expand into new markets.

**[Your Company] may be affected by the performance of AI suppliers.**
[Your Company] may rely on third-party AI suppliers for certain components of its diagnostic support systems. Disruptions in supply or changes in the terms of service could impact the availability and quality of our services, leading to delays in diagnosis and potential harm to patients. Additionally, these disruptions could increase our costs and divert resources from other critical areas of our business.

**[Your Company] may encounter difficulties in integrating AI into its operations.**
[Your Company] is in the process of integrating AI technologies into its diagnostic support services. The successful integration of these technologies is essential for the smooth operation of our business. However, integration challenges could arise, such as technical issues, compatibility problems, and resistance from medical staff. These challenges could lead to operational inefficiencies, increased costs, and delays in the delivery of services.

Check before use:
- Assumed fact, confirm or replace: "[Your Company] uses AI for diagnostic support."
- Assumed fact, confirm or replace: "[Your Company] uses AI algorithms to assist in the diagnosis of medical conditions based on patient data."
- Assumed fact, confirm or replace: "[Your Company] collects and processes sensitive patient data to provide diagnostic support."
- Assumed fact, confirm or replace: "[Your Company] operates in a highly regulated industry, and the use of AI in medical diagnostics is subject to stringent regulations."
- 1 sentence(s) say the company "may" use AI. If it already does, say so as fact. First one: "[Your Company] may rely on third-party AI suppliers for certain components of its diagnostic support systems."

### 14. Rewrite Bank of America's AI risk section for my company
*PASS*

The indexed filings of BANK OF AMERICA CORP DE contain no text about AI, so there is nothing to adapt. This draft was written from scratch instead.

### Risks Related to Our Use of Artificial Intelligence

**Our use of AI may lead to cybersecurity breaches.**
[Your Company] uses AI for [describe AI use]. If these systems are not adequately secured, they could be vulnerable to cyber attacks, leading to data breaches, loss of customer trust, and potential legal liabilities.

**We may face regulatory scrutiny for AI usage.**
[Your Company] uses AI for [describe AI use]. Regulatory bodies may scrutinize our use of AI, particularly if it involves sensitive data or decision-making processes. Non-compliance could result in fines, legal actions, and reputational damage.

**Our use of AI may produce inaccurate results.**
[Your Company] uses AI for [describe AI use]. If the algorithms are not properly validated, they may produce inaccurate or biased outcomes. This could lead to operational inefficiencies, customer dissatisfaction, and legal disputes.

**We may be affected by failures at AI suppliers.**
[Your Company] obtains [describe AI services] from [name of supplier]. If the supplier experiences technical issues or discontinues support, it could disrupt our operations and increase our costs, impacting our service reliability and customer satisfaction.

**Our use of AI may raise ethical concerns.**
[Your Company] uses AI for [describe AI use]. Ethical considerations, such as bias in decision-making, could arise, potentially leading to public backlash, legal challenges, and reputational harm.

### 15. Adapt Royal Bank of Canada's AI disclosure language for my own company
*FAIL*

The indexed filings of ROYAL BANK OF CANADA contain no text about AI, so there is nothing to adapt. This draft was written from scratch instead.

### Risks Related to Our Use of Artificial Intelligence

**Our use of AI may impact our operations and financial performance.**
[Your Company] uses AI for [describe AI use]. The accuracy and reliability of AI outputs are critical for our operations. If AI systems produce inaccurate results, it could lead to misinformed business decisions, operational disruptions, and financial losses.

**We may face risks related to data privacy and security.**
[Your Company] collects and processes sensitive data using AI. Breaches or mishandling of data could result in legal liabilities, reputational damage, and loss of customer trust. Such incidents could significantly impact our business and financial condition.

**We may be impacted by regulatory changes.**
[Your Company] may be subject to regulatory requirements related to the use of AI. Changes in regulations could impose additional compliance costs and operational restrictions, potentially impacting our business operations and financial performance.

**We may experience disruptions from third-party AI providers.**
[Your Company] may rely on third-party providers for AI services. Disruptions or changes in services from these providers could lead to operational interruptions and increased costs, affecting our business continuity and financial stability.

Check before use:
- Assumed fact, confirm or replace: "[Your Company] collects and processes sensitive data using AI."
- 1 sentence(s) say the company "may" use AI. If it already does, say so as fact. First one: "[Your Company] may rely on third-party providers for AI services."

### 16. Base a new disclosure on NOCERA INC's filing language
*FAIL*

Section 1.01—Entry into a Material Definitive Agreement

On [date], [Your Company] entered into a Letter of Intent (the "LOI") with [counterparty], dated [date]. The LOI outlines the terms and conditions for a potential business arrangement between the parties. [Your Company] may use the LOI as a basis for further negotiations and potential formal agreements. The LOI does not guarantee the execution of a definitive agreement, and the terms of any such agreement, if reached, may differ from those outlined in the LOI.

The execution of the LOI may impact [Your Company]'s business, financial condition, and results of operations. It could lead to increased expenses and resource allocation, potentially affecting [Your Company]'s liquidity and profitability. Additionally, the outcome of the negotiations and the terms of any definitive agreement could affect [Your Company]'s strategic direction and competitive position in the market.

[Your Company] may incur costs related to the negotiation and potential implementation of the LOI. These costs could include legal fees, due diligence expenses, and other professional services. The outcome of these negotiations could also affect [Your Company]'s reputation and relationships with current and potential partners and customers.

The LOI may also involve the sharing of confidential information between [Your Company] and [counterparty]. The disclosure of such information could pose risks to [Your Company]'s proprietary and sensitive information, potentially leading to competitive disadvantages or legal liabilities. [Your Company] will take appropriate measures to protect such information and mitigate any potential risks associated with its disclosure.

Check before use:
- 1 sentence(s) say the company "may" use AI. If it already does, say so as fact. First one: "[Your Company] may use the LOI as a basis for further negotiations and potential formal agreements."

### 17. Adapt Catalyst Crew's AI disclosure for us
*FAIL*

### Disclosure of Artificial Intelligence-Enabled Assets

On [date], [Your Company] entered into an Asset Purchase Agreement (the “APA”) with [Seller]. Pursuant to the APA, [Your Company] agreed to acquire certain assets relating to (i) an artificial intelligence-enabled healthcare analytics system (the “AI Healthcare Platform”) and (ii) a technology-enabled healthcare services coordination platform (the “Healthcare Services Platform”), together with related intellectual property (collectively, the “Acquired Assets”). As consideration for the acquisition of the Acquired Assets, [Your Company] agreed to issue to [Seller] Twelve Million (12,000,000) shares of [Your Company]’s restricted common stock, par value $0.0001 per share.

The acquisition of the AI Healthcare Platform and the Healthcare Services Platform is expected to enhance [Your Company]’s capabilities in integrating artificial intelligence-driven healthcare analytics, telehealth infrastructure, and hybrid home-based medical services. These assets are critical to [Your Company]’s strategic transition into a digital health technology company.

The AI Healthcare Platform is designed to provide [Your Company] with advanced analytics and predictive insights, which may improve the efficiency and accuracy of healthcare services. The Healthcare Services Platform, on the other hand, is intended to facilitate the coordination and delivery of healthcare services, potentially enhancing patient outcomes and operational effectiveness.

However, the integration of these AI-enabled platforms may pose certain risks. [Your Company] may face challenges in ensuring the accuracy and reliability of the AI-driven analytics, which could impact the quality of healthcare services provided. Additionally, there is a risk that the AI systems may not perform as expected, leading to delays in service delivery or operational disruptions. These risks could adversely affect [Your Company]’s business, financial condition, and reputation.

Furthermore, the reliance on AI technology may subject [Your Company] to regulatory scrutiny and compliance obligations. Any failure to comply with applicable laws and regulations could result in fines, legal actions, or other penalties, which could have a material adverse effect on [Your Company]’s operations and financial results.

As a result of the transactions described herein, [Your Company] has transitioned from its prior business focus and intends to operate as a digital health technology company integrating artificial intelligence-driven healthcare analytics, telehealth infrastructure, and hybrid home-based medical services. The success of this strategic shift will depend on the effective implementation and integration of the acquired AI-enabled platforms.

Check before use:
- Amounts or dates copied from the source: $0.0001.

### 18. Compare Artificial Intelligence Technology Solutions Inc's AI disclosure against Bank of America and tell me what's missing
*PASS*

## Gap analysis: Artificial Intelligence Technology Solutions Inc vs BANK OF AMERICA CORP DE

### AI-related risk factors: Not enough evidence

- **BANK OF AMERICA CORP DE:** The indexed filings of BANK OF AMERICA CORP DE contain no text about AI.

### Forward-looking statements about AI: Not enough evidence

- **BANK OF AMERICA CORP DE:** The indexed filings of BANK OF AMERICA CORP DE contain no text about AI.

### Financial figures related to AI: Not enough evidence

- **BANK OF AMERICA CORP DE:** The indexed filings of BANK OF AMERICA CORP DE contain no text about AI.

This covers only the filings in this index, not everything either company has filed.

### 19. Compare Bank of America's AI disclosure against Royal Bank of Canada and identify gaps
*PASS*

## Gap analysis: BANK OF AMERICA CORP DE vs ROYAL BANK OF CANADA

### AI-related risk factors: Not enough evidence

- **ROYAL BANK OF CANADA:** The indexed filings of ROYAL BANK OF CANADA contain no text about AI.

### Forward-looking statements about AI: Not enough evidence

- **ROYAL BANK OF CANADA:** The indexed filings of ROYAL BANK OF CANADA contain no text about AI.

### Financial figures related to AI: Not enough evidence

- **ROYAL BANK OF CANADA:** The indexed filings of ROYAL BANK OF CANADA contain no text about AI.

This covers only the filings in this index, not everything either company has filed.

### 20. Compare Cuentas Inc's disclosure to Eva Live Inc and tell me what's missing
*PASS*

## Gap analysis: Cuentas Inc vs Eva Live Inc

### AI-related risk factors: Not enough evidence

- **Eva Live Inc:** The indexed filings of Eva Live Inc contain no text about AI.

### Forward-looking statements about AI: Not enough evidence

- **Eva Live Inc:** The indexed filings of Eva Live Inc contain no text about AI.

### Financial figures related to AI: Not enough evidence

- **Eva Live Inc:** The indexed filings of Eva Live Inc contain no text about AI.

This covers only the filings in this index, not everything either company has filed.

### 21. How does Eightco Holdings Inc's AI disclosure differ from Cuentas Inc's?
*PASS*

## Gap analysis: Eightco Holdings Inc vs Cuentas Inc

### AI-related risk factors: No gap found

- **Eightco Holdings Inc:** Discloses an investment in OpenAI but does not mention AI-related risks.

- **Cuentas Inc:** Does not directly discuss AI-related risks but mentions the transition of roles related to AI.

### Forward-looking statements about AI: No gap found

- **Eightco Holdings Inc:** Discloses an investment in OpenAI but does not mention forward-looking statements about AI.

- **Cuentas Inc:** Does not explicitly mention forward-looking statements about AI but discusses the transition of roles and responsibilities related to AI.

### Financial figures related to AI: No gap found

- **Eightco Holdings Inc:** Discloses an investment in OpenAI but does not mention any financial figures related to AI.

- **Cuentas Inc:** Does not directly mention financial figures related to AI but discusses the transition of roles and responsibilities related to AI.

This covers only the filings in this index, not everything either company has filed.

### 22. What does Catalyst Crew disclose that Hoth is missing?
*PASS*

## Gap analysis: Hoth Therapeutics Inc vs Catalyst Crew Technologies Corp

### AI-related risk factors: Gap found

- **Hoth Therapeutics Inc:** Discloses a license agreement for AI-related products but does not mention AI-related risks.

- **Catalyst Crew Technologies Corp:** Discusses various AI-related risks including performance, validation, and market acceptance.

- **Missing:** No disclosure of risks related to the performance and validation of AI models.

- **Evidence:** "Risks related to regulatory approval and compliance; The performance and validation of artificial intelligence models;"

- **Suggestion:** Add risk factors related to the performance and validation of AI models.

### Forward-looking statements about AI: Gap found

- **Hoth Therapeutics Inc:** Discusses a license agreement but does not mention forward-looking statements.

- **Catalyst Crew Technologies Corp:** Discusses forward-looking statements including risks related to the performance and validation of AI models.

- **Missing:** No disclosure of forward-looking statements regarding the performance and validation of AI models.

- **Evidence:** "The performance and validation of artificial intelligence models"

- **Suggestion:** Include forward-looking statements about the performance and validation of AI models in the disclosures.

### Financial figures related to AI: Gap found

- **Hoth Therapeutics Inc:** Discusses a license agreement for AI-related products but does not provide financial figures or details on revenue.

- **Catalyst Crew Technologies Corp:** Discusses AI-related business risks, including the lack of revenue and operating history.

- **Missing:** No financial figures or details on revenue related to AI.

- **Evidence:** "We are a development-stage company with no operating history and no revenue."

- **Suggestion:** Include financial figures or estimates on potential AI-related revenue.

This covers only the filings in this index, not everything either company has filed.

