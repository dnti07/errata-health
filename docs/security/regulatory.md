# Regulatory decisions before deployment

[ASSUMPTION] This release is a synthetic research exercise. It has no authorisation for patient care. A facility must commission a local legal assessment, a clinical safety review and an independent security review before introducing records, recording anyone or influencing a care decision. The questions below organise that review. No feature has received a device classification.

## How to apply the decision paths

[ASSUMPTION] First freeze a feature version, its public claims, intended users, inputs, outputs, time pressure, foreseeable misuse and consequence of error. Reassess each feature separately when the model, user or intended purpose changes. A human signature alone cannot settle the classification.

[ASSUMPTION] The table below is a routing decision for the project. A means document the administrative use and seek clearance for that narrow scope. M means hold for medical software assessment. I means hold for in vitro diagnostic software and laboratory review. U means counsel must test the US clinical decision support exclusion. Every unresolved branch stays off. Each regional column continues in the decision path below.

| Function and trigger | India | United States | EU and UK |
|---|---|---|---|
| Scribe only transcribes verbatim | A | A | A |
| Scribe interprets symptoms or prioritises findings | M | U or M | M |
| Summary only formats signed text | A | A | A |
| Summary infers urgency or changes a plan | M | M for patient use, U for professional support | M |
| Decision support offers patient-specific recommendations | M | U for professionals, M for patients | M |
| Patient assistant finds bookings or quotes records | A | A | A |
| Assistant recommends treatment or triages | M | M | M |
| Lab routes an already signed report unchanged | A | A | A |
| Algorithm interprets measurements or authorises a result | I | I and FDA review | I |

## India first

[STANDARD] The [Digital Personal Data Protection Act 2023](https://www.indiacode.nic.in/bitstream/123456789/22037/1/a2023-22.pdf), [commencement notification](https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf) and [2025 Rules](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf) set different start dates. Rule 1 places Rules 5–16, including the breach rule, in the 18-month tranche after Gazette publication. [UNVERIFIED] Counsel must check intervening amendments, corrigenda, exemptions and transition from the IT Act and sensitive-data rules on the proposed start date.

[ASSUMPTION] For each workflow, identify the Data Fiduciary, processors, lawful basis, notice language, child or guardian authority, withdrawal path, retention rule and cross-border restrictions. Test whether a person can decline optional recording and still access the same appointment. Treat separate consent for research and model training as a project requirement.

[STANDARD] Apply the [21 July 2026 CDSCO medical device software guidance](https://www.cdsco.gov.in/opencms/export/sites/CDSCO_WEB/Pdf-documents/Guidance-document-on-Medical-Device-Software-under-MDR-2017.pdf) under the Medical Devices Rules 2017. [ASSUMPTION] For A, confirm the manufacturer makes no medical-purpose claim. For M or I, have a specialist determine whether the software is standalone, part of a device or an accessory, then document risk class, licensing authority, evidence requirements and vigilance responsibilities before activation.

[STANDARD] Review the [ABDM privacy policy](https://abdm.gov.in/strapicms/uploads/privacypolicy_178041845b.pdf), [exchange guidance](https://abdm.gov.in/strapicms/uploads/HIP_HIU_Guidelines_f85df336ec.pdf), [Telemedicine Practice Guidelines](https://www.mohfw.gov.in/pdf/Telemedicine.pdf) and [NABL accreditation process](https://nabl-india.org/wp-content/uploads/2026/09/202508280508-NABL-100B-doc.pdf). [ASSUMPTION] Verify the applicable [Health Data Management Policy](https://abdm.gov.in/publications/policies_regulations/health_data_management_policy) edition, clinician registration and remote-care obligations. Check each laboratory location and test scope against ISO 15189:2022 evidence. Software alone conveys no accreditation.

## United States

[STANDARD] FDA's [clinical decision support guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/clinical-decision-support-software) and [decision aid](https://www.fda.gov/medical-devices/digital-health-center-excellence/step-6-software-function-intended-provide-clinical-decision-support) address the four statutory criteria. For U, assess whether the function avoids processing the specified medical images or signals, handles medical information, gives recommendations to a healthcare professional and enables independent examination of their basis without primary reliance. [ASSUMPTION] If any criterion fails or is uncertain, route to M. Document how a reviewer can actually assess each recommendation in the available time. Route I through FDA and the laboratory director's [CLIA review](https://www.cms.gov/medicare/quality/clinical-laboratory-improvement-amendments).

[ASSUMPTION] Determine covered entity and business associate roles, contracts, state-specific recording permission and the position of independent consumer apps. [STANDARD] Check the [FTC rule](https://www.ftc.gov/legal-library/browse/rules/health-breach-notification-rule) and [Washington consumer health law](https://www.atg.wa.gov/protecting-washingtonians-personal-health-data-and-privacy) separately. For actors subject to the Cures Act rules, [ONC addresses blanket result delays](https://healthit.gov/faq/would-preventing-harm-exception-cover-blanket-several-day-delay-release-laboratory-or-other/). [ASSUMPTION] Replace the exercise's urgent-result hold with a counsel-approved policy. Track clinician acknowledgement independently of patient access and record the specific exception, decision maker and expiry for any delay.

## European Union

[STANDARD] Begin with [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) Articles 6 and 9 for personal health information. Review processor obligations, the need for a data protection impact assessment under Article 35 and Chapter V transfer conditions. For M, examine the intended medical purpose and [MDR](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32017R0745) Annex VIII Rule 11 where applicable. For I, assess scope and classification separately under the [IVDR](https://eur-lex.europa.eu/eli/reg/2017/746/oj/eng).

[STANDARD] Under the [AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689), consider provider and deployer roles, Article 6 product and third-party conformity conditions and the separate Annex III route. [UNVERIFIED] Recheck the [application timetable](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) and current harmonised standards at deployment. [ASSUMPTION] Record reasons for any exclusion. Hold a regulated function pending conformity review and an approved post-market plan.

## United Kingdom

[STANDARD] Start with [MHRA software guidance](https://www.gov.uk/government/publications/software-and-artificial-intelligence-ai-as-a-medical-device) and [market rules](https://www.gov.uk/guidance/regulating-medical-devices-in-the-uk). For Great Britain, review the UK Medical Devices Regulations, registration, UKCA and applicable recognition of CE marking. For Northern Ireland, check EU device rules and CE or CE with UKNI as applicable. [ASSUMPTION] Confirm the exact route, transition dates and responsible party with counsel for M and I. Check UK GDPR and the Data Protection Act separately. For NHS England, assign manufacturer and deploying-organisation responsibilities under [DCB0129 and DCB0160](https://www.england.nhs.uk/long-read/digital-clinical-safety-assurance/).

## Breach notification decision log

[ASSUMPTION] Record discovery and awareness separately with time zone, affected people, data types, controller and processor contacts, risk reasoning, notification decisions and evidence of delivery. Open parallel jurisdictional clocks immediately. The privacy lead must verify the applicable trigger and any shorter contract, sector or state deadline. The selected rules below give starting points.

- [STANDARD] India. For covered entities and specified incidents, [CERT-In directions](https://www.cert-in.org.in/PDF/CERT-In_Directions_70B_28.04.2022.pdf) specify six hours from noticing or being informed. Separately, when DPDP Rule 7 applies, notify affected individuals and the Board without delay. Give the Board further details within 72 hours of awareness unless it permits an extension on written request.
- [STANDARD] United States. For covered breaches of unsecured protected health information, [HHS](https://www.hhs.gov/hipaa/for-professionals/breach-notification/index.html) specifies individual notice without unreasonable delay and within 60 days of discovery. Check the business associate duty to notify the covered entity. For 500 or more affected, check prompt HHS reporting within 60 days. For smaller breaches, the HHS deadline is 60 days after the discovery year ends. Check media triggers separately.
- [STANDARD] Covered consumer health services must also assess [FTC timing](https://www.ftc.gov/business-guidance/resources/complying-ftcs-health-breach-notification-rule-0). Affected-person notice is due without unreasonable delay and within 60 calendar days of discovery. For 500 or more, notify the FTC at the same time. Verify smaller-event reporting and any media obligations.
- [STANDARD] EU and UK. Under GDPR Articles 33–34 and [ICO guidance](https://ico.org.uk/for-organisations/report-a-breach/personal-data-breach/personal-data-breaches-a-guide/), controllers notify the relevant authority unless risk to people is unlikely, without undue delay and within 72 hours of awareness where feasible. Record reasons for lateness. High risk generally triggers prompt individual notice. Processors must promptly alert the controller.
