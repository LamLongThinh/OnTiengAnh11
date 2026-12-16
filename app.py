import json
import os
import re
import unicodedata
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="English 11 – Practice Tests & Listening",
    page_icon="🎧",
    layout="wide",
)

# Thư mục chứa file nghe mp3 (mặc định tìm cả ở thư mục gốc và thư mục audio/)
AUDIO_DIR = "audio"

AUDIO_ALIASES = {
    "test1_part1.mp3": "E11-PT1-PART 1.mp3",
    "test1_part2.mp3": "E11-PT1-PART 2.mp3",
    "test2_part1.mp3": "E11-PT2-PART 1.mp3",
    "test2_part2.mp3": "E11-PT2-PART 2.mp3",
    "test3_part1.mp3": "E11-PT3-PART 1.mp3",
    "test3_part2.mp3": "E11-PT3-PART 2.mp3",
    "test4_part1.mp3": "E11-PT4-PART 1.mp3",
    "test4_part2.mp3": "E11-PT4-PART 2.mp3",
    "test5_part1.mp3": "E11-PT5-PART 1.mp3",
    "test5_part2.mp3": "E11-PT5-PART 2.mp3",
}

# =====================================================================
# 1. NGÂN HÀNG ĐỀ: TRẮC NGHIỆM 11 (tracnghiem11.docx)
# =====================================================================
MCQ_11 = [
    # ======================== PRACTICE TEST 1 ========================
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 11. Teenagers should take part in ______ activities such as walking, running, or swimming.", "opts": ["physics", "physician", "physical", "physically"], "ans": 2},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 12. I’ve stopped eating fast food and ______ bad habits, such as staying up late.", "opts": ["gone on", "looked after", "turned off", "given up"], "ans": 3},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 13. For a long and healthy life, you should _______ sweets and fast food.", "opts": ["look up to", "put up with", "take care of", "cut down on"], "ans": 3},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 14. Taking regular exercise and eating a _____ diet are the key to a long and healthy life.", "opts": ["balanced", "active", "mental", "infectious"], "ans": 0},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 15. Start by looking at food labels, ______ attention to ingredients and nutrients, such as vitamins and minerals.", "opts": ["making", "getting", "paying", "doing"], "ans": 2},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 16. Doctors have made great advances in the ______ of many serious diseases.", "opts": ["celebration", "treatment", "activity", "lifestyle"], "ans": 1},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 17. Nam ______ from a serious headache last night after staying up too late to study for his exam.", "opts": ["suffered", "has suffered", "suffers", "is suffering"], "ans": 0},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 18. My brother ______ out at the local gym since he decided to improve his muscle strength.", "opts": ["works", "worked", "has worked", "is working"], "ans": 2},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 19. My grandfather ______ his 90th birthday, yet he is still active and full of energy.", "opts": ["just had", "has just had", "is just having", "just has"], "ans": 1},
    {"part": "Practice Test 1", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 20. She ______ well last night because she had a terrible headache.", "opts": ["doesn't sleep", "hasn't slept", "wasn't sleeping", "didn't sleep"], "ans": 3},

    {
        "part": "Practice Test 1",
        "section": "READING – Part 1. Read the leaflet and choose the best option (21–25)",
        "passage": (
            "**HOW TO LIVE LONG AND HEALTHY**\n\n"
            "Have you ever wondered what it takes to live a long and healthy life? The answer is not just about genetics; your daily habits **(21) ______** an equally important role. People who live long lives often follow **(22) ______** that keep them physically and mentally active.\n\n"
            "One important habit is having a balanced diet using fresh, whole foods like vegetables, fruits, and nuts. Another step toward good health is to avoid **(23) ______** processed foods. Physical activity is also crucial. Whether it’s walking, swimming, or yoga, these activities can keep your body fit and your mind sharp. You should also develop meaningful relationships, which are shown to be beneficial to emotional well-being. Many studies suggest that connecting with others is vital for good health. **(24) ______**, spending regular time with family and friends can significantly boost your mental well-being.\n\n"
            "Lastly, having a sense of purpose in life helps reduce stress and improves overall happiness. Start by making small, realistic changes to your routine at the beginning. By following these tips, many people lead a life that is not only long but also full of **(25) ______** moments."
        ),
        "q": "Question 21.",
        "opts": ["play", "put", "take", "do"],
        "ans": 0,
    },
    {"part": "Practice Test 1", "section": "READING – Part 1. Read the leaflet and choose the best option (21–25)", "q": "Question 22.", "opts": ["simple routines daily", "routines daily simple", "daily simple routines", "simple daily routines"], "ans": 3},
    {"part": "Practice Test 1", "section": "READING – Part 1. Read the leaflet and choose the best option (21–25)", "q": "Question 23.", "opts": ["to use", "using", "use", "to using"], "ans": 1},
    {"part": "Practice Test 1", "section": "READING – Part 1. Read the leaflet and choose the best option (21–25)", "q": "Question 24.", "opts": ["Because", "Besides", "However", "Therefore"], "ans": 1},
    {"part": "Practice Test 1", "section": "READING – Part 1. Read the leaflet and choose the best option (21–25)", "q": "Question 25.", "opts": ["exciting", "excited", "excitement", "excitingly"], "ans": 0},

    {
        "part": "Practice Test 1",
        "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)",
        "passage": (
            "Everyone knows that good sleep is vitally important for our health. Not everyone knows how important it is to sleep in the dark. A new report says that sleeping with the light on could be bad for our health. Researchers say that turning off the light when we sleep helps to keep away diabetes and heart diseases. Sleeping with the light on could increase the risk of getting these diseases. The researchers said that around 40 percent of people sleep with some sort of artificial light. They said even the light from a television or alarm clock could affect our health. They added that the worst thing to sleep with is a main light. Sleeping in the dark is more difficult for people who live in cities where there is a lot of outdoor light at night.\n\n"
            "The researchers are from the Northwestern University Feinberg School of Medicine in Chicago, USA. Dr Phyllis Zee, who is an expert in sleep medicine, is the lead researcher. She said that it is healthier for us to turn off all lights when we sleep. Her team conducted a study of the blood sugar levels of 20 people after nights of sleep. The people who slept with a light on had higher blood sugar levels the next morning compared to those who slept in total darkness. Dr. Zee said this is because light stimulates brain activity, which raises blood sugar levels. She said there are three things we can do to reduce the risk of illness. The first thing is we should turn off the lights. Moreover, we should never sleep with white or blue light. Finally, it is a good idea to use a blackout curtain or wear an eye mask."
        ),
        "q": "Question 26. What is the best title for the passage?",
        "opts": ["Light and the Risk of Illness", "Sleep and Light", "Sleep and the Risk of Illness", "Sleep and Sleep Medicine"],
        "ans": 0,
    },
    {"part": "Practice Test 1", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 27. Why do people who live in cities find sleeping in the dark difficult?", "opts": ["Because all people in cities never turn off the lights when they sleep.", "Because they sleep with an artificial light, like a television.", "Because there is a lot of outdoor light at night in cities.", "Because people in cities like sleeping with white or blue light."], "ans": 2},
    {"part": "Practice Test 1", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 28. The word \"stimulates\" in paragraph 2 is CLOSEST in meaning to ______.", "opts": ["examines", "generates", "expands", "encourages"], "ans": 3},
    {"part": "Practice Test 1", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 29. The pronoun \"They\" in paragraph 1 refers to ______.", "opts": ["researchers", "diabetes diseases", "people in cities", "heart diseases"], "ans": 0},
    {"part": "Practice Test 1", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 30. Which of the following is NOT mentioned as the things that we can do to reduce the risk of illness?", "opts": ["use a blackout curtain or wear an eye mask", "never sleep with white or blue light", "talk to an expert in sleep medicine", "turn off the lights"], "ans": 2},

    # ======================== PRACTICE TEST 2 ========================
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 11. Children should ______ their parents, even when they have different opinions about some issues.", "opts": ["create", "respect", "argue", "behave"], "ans": 1},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 12. My cousin lives with his parents, grandparents, and two uncles. He belongs to a/an _____ family.", "opts": ["nuclear", "single-parent", "extended", "blended"], "ans": 2},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 13. Mr. John is an engineer and expects his son to follow ______ his footsteps.", "opts": ["up", "in", "on", "at"], "ans": 1},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 14. The ______ arises when Jack and his parents have considerable disagreement on his choice of university.", "opts": ["belief", "experience", "agreement", "conflict"], "ans": 3},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 15. Gen Zers are very ______ and able to experiment with social platforms to suit their needs.", "opts": ["creative", "create", "creatively", "creativity"], "ans": 0},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 16. My parents are always open to different views. I ______ agree with their opinions.", "opts": ["have to", "must", "don’t have to", "mustn’t"], "ans": 2},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 17. Lots of women in the past ______ stay at home, look after their children, and do all housework.", "opts": ["must", "ought", "had to", "have to"], "ans": 2},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 18. I think parents ______ limit their children’s screen time to protect their eyesight.", "opts": ["had to", "don’t have to", "shouldn’t", "should"], "ans": 3},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 19. You ______ wear shorts to school. It's against the school rules.", "opts": ["mustn't", "have to", "should", "don't have to"], "ans": 0},
    {"part": "Practice Test 2", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 20. I think parents ______ compare their children to other's. They will become less confident in their abilities.", "opts": ["should", "have to", "mustn’t", "shouldn’t"], "ans": 3},

    {
        "part": "Practice Test 2",
        "section": "READING – Part 1. Read the passage and choose the best option (21–25)",
        "passage": (
            "**BRIDGING THE GENERATION GAP**\n\n"
            "Generational differences often create challenges, but understanding and communication can **(21) ______** these divides. Younger people tend to adopt technology easily, while **(22) ______** older generations may find it harder to adapt. However, every generation brings unique strengths that enrich family life.\n\n"
            "**Positive Actions**\n"
            "- Spend time together as a family and share experiences. This helps **(23) ______** bonds and mutual understanding.\n"
            "- Use technology wisely. For instance, organize video calls **(24) ______** family members who live far away can stay connected.\n"
            "- Appreciate each generation’s value. While older members often have much wisdom to share, younger members can introduce fresh ideas and energy.\n"
            "- Focus on kindness and respect, which are the essential **(25) ______** of strong relationships."
        ),
        "q": "Question 21.",
        "opts": ["narrow", "widen", "create", "solve"],
        "ans": 0,
    },
    {"part": "Practice Test 2", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 22.", "opts": ["another", "other", "others", "the others"], "ans": 1},
    {"part": "Practice Test 2", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 23.", "opts": ["carry out", "take place", "build up", "break down"], "ans": 2},
    {"part": "Practice Test 2", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 24.", "opts": ["while", "because", "although", "so that"], "ans": 3},
    {"part": "Practice Test 2", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 25.", "opts": ["ground", "foundation", "support", "infrastructure"], "ans": 1},

    {
        "part": "Practice Test 2",
        "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)",
        "passage": (
            "The family dynamic evolves as a teen matures and can test the parent-teen relationship. With both sides feeling mixed emotions, this time can be challenging.\n\n"
            "Puberty brings lots of emotions for teens and is a time of readjustment for the whole family. Parents have a huge influence on a young child’s values and interests, and so it can often feel hard for them to separate from their teen, who wants to develop their own identity and to have new freedoms. **This** may lead to conflict, as both parents and teens need time to figure out how to adapt the relationship.\n\n"
            "As teens get older, it is important for them to take on responsibilities. This highlights the valuable contribution each family member makes to a home and teaches teens about what it’s like to be an adult. Setting clear rules about routine and home life helps teens to know what’s expected of them - even if they do complain or resist. Expectations go both ways, however, and so constant communication and flexibility, when necessary, will help avoid conflict.\n\n"
            "It is important for parents and teens to overcome life’s many distractions in order to spend quality time together. For parents, maintaining a close relationship with a teen who is preprogrammed to separate from them can be tricky, but it helps to be present and **willing**. Talking about the things that are going well is as helpful as discussing areas of conflict."
        ),
        "q": "Question 26. What is the main idea of the passage?",
        "opts": ["Puberty of teenagers", "Teens’ romantic relationship", "Parent-teen relationship", "Teens’ responsibilities"],
        "ans": 2,
    },
    {"part": "Practice Test 2", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 27. According to the passage, who are pointed out to considerably influence young child?", "opts": ["their peers", "their teachers", "their parents", "famous people"], "ans": 2},
    {"part": "Practice Test 2", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 28. The word “This” in paragraph 2 refers to ________.", "opts": ["Puberty brings lots of emotions for teens", "Parents have a huge influence on a young child’s values and interests", "Both parents and teens need time to adapt the relationship", "Parents cannot separate from their teens who want to be free"], "ans": 3},
    {"part": "Practice Test 2", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 29. The word “willing” is CLOSEST in meaning to ______.", "opts": ["shocked", "ready", "strict", "sympathetic"], "ans": 1},
    {"part": "Practice Test 2", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 30. Which of the following is NOT TRUE about the solution as teens get older?", "opts": ["Complain and resist", "Communicate constantly", "Set rules about routine and home life", "Ask teens to take on responsibilities"], "ans": 0},

    # ======================== PRACTICE TEST 3 ========================
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 11. The rooftop garden of the new skyscraper _______ wonderful with thousands of blooming flowers and lush green trees.", "opts": ["looks", "is looking", "was looking", "has been looking"], "ans": 0},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 12. Many urban planners _______ that smart sensors will drastically reduce traffic congestion in megacities by 2050.", "opts": ["are believing", "have been believing", "were believing", "believe"], "ans": 3},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 13. What are you doing? — I _______ the milk in this carton to see if it has gone sour.", "opts": ["smell", "smelled", "am smelling", "have smelled"], "ans": 2},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 14. Despite the high population density, the new eco-district _______ surprisingly peaceful and clean.", "opts": ["is remaining", "remains", "was remaining", "remain"], "ans": 1},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 15. The city council _______ of building a solar-powered monorail system to connect all suburban areas.", "opts": ["thinks", "thought", "is thinking", "was thought"], "ans": 2},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 16. To ensure long-term _______, future cities must rely heavily on renewable energy and waste recycling.", "opts": ["sustain", "sustainable", "sustainably", "sustainability"], "ans": 3},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 17. In a smart city, residents can easily interact _______ local authorities through dedicated mobile applications.", "opts": ["with", "on", "for", "at"], "ans": 0},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 18. Installing smart street lighting and energy-efficient appliances helps cities _______ a significant impact on reducing carbon emissions.", "opts": ["do", "make", "take", "get"], "ans": 1},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 19. If we do not transition to clean energy soon, major metropolitan areas will _______ fossil fuels within a few decades.", "opts": ["put up with", "look forward to", "run out of", "get along with"], "ans": 2},
    {"part": "Practice Test 3", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 20. Thanks to advanced healthcare facilities and green spaces, the city offers a very high _______ of living for its citizens.", "opts": ["infrastructure", "standard", "sensor", "skyscraper"], "ans": 1},

    {
        "part": "Practice Test 3",
        "section": "READING – Part 1. Read the passage and choose the correct answer (21–25)",
        "passage": (
            "By 2050, nearly 70% of the world's population is projected to live in urban areas. To accommodate this massive **influx** without exhausting natural resources, architects and urban planners are developing the concept of \"smart eco-cities.\" Unlike traditional metropolises dominated by concrete and fossil-fuel vehicles, these future cities integrate digital technology with nature. High-rise buildings will feature vertical forests—balconies planted with trees and shrubs **that** absorb carbon dioxide, filter dust, and naturally cool indoor temperatures.\n\n"
            "Furthermore, artificial intelligence (AI) will manage the city's core infrastructure. Smart grids will distribute renewable energy from solar panels and wind turbines based on real-time demand, eliminating power waste. Autonomous electric shuttles will replace private cars, communicating with traffic sensors to prevent gridlock. However, transitioning to smart cities also raises concerns about data privacy, as interconnected cameras and sensors continuously collect information about residents' daily movements. Balancing technological efficiency with personal security will remain a top priority for future city leaders."
        ),
        "q": "Question 21. What is the main idea of the passage?",
        "opts": ["The architectural history of vertical forests in modern skyscrapers", "The features, benefits, and privacy challenges of future smart eco-cities", "Why artificial intelligence will completely replace human urban planners", "The negative effects of rapid population growth on rural areas"],
        "ans": 1,
    },
    {"part": "Practice Test 3", "section": "READING – Part 1. Read the passage and choose the correct answer (21–25)", "q": "Question 22. The word “influx” in paragraph 1 is closest in meaning to _______.", "opts": ["sudden shortage of resources", "arrival of a large number of people", "gradual decrease in population", "construction of tall buildings"], "ans": 1},
    {"part": "Practice Test 3", "section": "READING – Part 1. Read the passage and choose the correct answer (21–25)", "q": "Question 23. The word “that” in paragraph 1 refers to _______.", "opts": ["high-rise buildings", "vertical forests", "balconies", "trees and shrubs"], "ans": 3},
    {"part": "Practice Test 3", "section": "READING – Part 1. Read the passage and choose the correct answer (21–25)", "q": "Question 24. According to paragraph 2, how do smart grids prevent power waste?", "opts": ["By shutting down electricity in uninhabited districts at night", "By distributing renewable energy according to real-time demand", "By encouraging residents to install private wind turbines", "By replacing solar panels with high-capacity batteries"], "ans": 1},
    {"part": "Practice Test 3", "section": "READING – Part 1. Read the passage and choose the correct answer (21–25)", "q": "Question 25. What is mentioned as a major concern about transitioning to smart cities?", "opts": ["High maintenance costs of vertical forests", "Traffic gridlock caused by autonomous shuttles", "Data privacy due to continuous monitoring by cameras and sensors", "Lack of renewable energy sources in urban centers"], "ans": 2},

    {
        "part": "Practice Test 3",
        "section": "READING – Part 2. Read the passage and choose the best option (26–30)",
        "passage": (
            "Modern urban development is rapidly transforming how people live, commute, and interact with their surrounding environment. As populations in major metropolises continue to expand rapidly, visionary city planners are redesigning traditional neighborhoods to reduce air pollution and severe traffic congestion. Many progressive cities are creating dedicated pedestrian zones **(26) _______** residents can walk and cycle safely without worrying about heavy traffic or toxic exhaust fumes. **(27) _______**, local governments are investing heavily in green roofs, vertical gardens, and expansive urban parks to cool city temperatures and improve overall air quality.\n\n"
            "In these eco-friendly communities, smart technology plays a central role in daily urban management. For example, **(28) _______** household waste is automatically collected and recycled through underground pneumatic sorting systems, significantly reducing the need for traditional landfills. City authorities also upgrade modern public transit networks and actively encourage local citizens to **(29) _______** use of electric buses and shared bicycles instead of driving private petrol vehicles. Furthermore, intelligent sensor networks continuously monitor energy consumption across residential skyscrapers and automatically adjust street lighting based on real-time pedestrian movement. As a result of these coordinated sustainability efforts, urban life is becoming much more **(30) _______**, offering cleaner air, lower carbon footprints, and stronger community connections for future generations."
        ),
        "q": "Question 26.",
        "opts": ["which", "where", "whose", "whom"],
        "ans": 1,
    },
    {"part": "Practice Test 3", "section": "READING – Part 2. Read the passage and choose the best option (26–30)", "q": "Question 27.", "opts": ["However", "Therefore", "In addition", "For example"], "ans": 2},
    {"part": "Practice Test 3", "section": "READING – Part 2. Read the passage and choose the best option (26–30)", "q": "Question 28.", "opts": ["several", "a great number of", "many", "a large amount of"], "ans": 3},
    {"part": "Practice Test 3", "section": "READING – Part 2. Read the passage and choose the best option (26–30)", "q": "Question 29.", "opts": ["take", "do", "put", "make"], "ans": 3},
    {"part": "Practice Test 3", "section": "READING – Part 2. Read the passage and choose the best option (26–30)", "q": "Question 30.", "opts": ["crowded", "livable", "polluted", "outdated"], "ans": 1},

    # ======================== PRACTICE TEST 4 ========================
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 11. The main goals of the ASEAN Youth Volunteer Program are ______ youth volunteering and helping the development of the ASEAN community.", "opts": ["promoting", "reducing", "proposing", "selecting"], "ans": 0},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 12. The exchange programme between Viet Nam and other ASEAN countries provides students with an ______ opportunity to learn about different cultures and traditions.", "opts": ["annual", "time-consuming", "eye-opening", "open-minded"], "ans": 2},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 13. Vietnam sent a ______ to attend the ASEAN Summit held in Bangkok.", "opts": ["representation", "represent", "representatively", "representative"], "ans": 3},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 14. ASEAN countries should ______ greater efforts to promote cultural exchange and cooperation among young people.", "opts": ["do", "make", "take", "have"], "ans": 1},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 15. My friends suggested ______ about Vietnamese traditional culture for our team project.", "opts": ["present", "to presenting", "presenting", "to present"], "ans": 2},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 16. He is looking forward to _______ this result from this contest.", "opts": ["receive", "receiving", "to receive", "to receiving"], "ans": 1},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 17. ______ different cultures helps students become more open-minded and understanding.", "opts": ["Explore", "Explored", "Explores", "Exploring"], "ans": 3},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 18. One of the most effective ways to strengthen ASEAN cooperation is ______ cultural exchanges among young people.", "opts": ["promote", "to promoting", "promoting", "promoted"], "ans": 2},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 19. The children couldn't help ______ when they watched the traditional performance.", "opts": ["smile", "to smile", "smiling", "smiled"], "ans": 2},
    {"part": "Practice Test 4", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 20. Singapore has made a huge contribution ______ scholarships for ASEAN’s students.", "opts": ["of", "with", "to", "in"], "ans": 2},

    {
        "part": "Practice Test 4",
        "section": "READING – Part 1. Read the passage and choose the best option (21–25)",
        "passage": (
            "**ASEAN: A COMMUNITY OF COOPERATION**\n\n"
            "ASEAN is an important regional organisation that brings Southeast Asian countries together. Its main goal is to promote peace, stability and economic development. Through cooperation, member countries can **(21) ______** strong connections and support one another in different areas.\n\n"
            "**Working Together for a Better Future**\n"
            "- ASEAN organises many cultural and educational activities **(22) ______** help young people understand different traditions and lifestyles.\n"
            "- Students are encouraged to participate in exchange programmes **(23) ______** they can improve their communication skills and learn about other cultures.\n"
            "- There are **(24) ______** opportunities for young people to study, work and travel in ASEAN countries. These experiences help them become more confident and independent.\n"
            "- ASEAN countries also work together to solve common problems and promote regional **(25) ______**.\n\n"
            "Through unity and cooperation, ASEAN can create a better future for all its members."
        ),
        "q": "Question 21.",
        "opts": ["build", "do", "take", "make"],
        "ans": 0,
    },
    {"part": "Practice Test 4", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 22.", "opts": ["who", "which", "where", "when"], "ans": 1},
    {"part": "Practice Test 4", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 23.", "opts": ["although", "because", "so that", "despite"], "ans": 2},
    {"part": "Practice Test 4", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 24.", "opts": ["much", "a little", "few", "many"], "ans": 3},
    {"part": "Practice Test 4", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 25.", "opts": ["cooperation", "competition", "pollution", "population"], "ans": 0},

    {
        "part": "Practice Test 4",
        "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)",
        "passage": (
            "ASEAN, or the Association of Southeast Asian Nations, is a regional organisation that brings countries in Southeast Asia together. It was established in 1967 to promote peace, stability and economic growth in the region. Today, ASEAN has ten member states, including Vietnam, and plays an important role in strengthening relationships among its members.\n\n"
            "Vietnam joined ASEAN in 1995, which marked an important step in its international integration. Since then, the country has actively participated in various regional activities. Through ASEAN, Vietnam has had more opportunities to develop trade, attract foreign investment and strengthen cultural exchanges with other countries. **These** activities also help Vietnamese people understand different cultures and traditions.\n\n"
            "Education and youth development are important parts of ASEAN cooperation. Many exchange programmes and international activities are organised to give students opportunities to meet young people from other countries. By taking part in these programmes, students can improve their English skills, share experiences and learn about different ways of life. They can also develop important skills such as teamwork, communication and problem-solving.\n\n"
            "However, ASEAN countries still face several challenges, including environmental pollution, climate change and economic differences. To deal with these problems, member states need to work together and show a strong **commitment** to regional cooperation. Every country should contribute its efforts to building a peaceful, united and prosperous ASEAN Community."
        ),
        "q": "Question 26. What is the main idea of the passage?",
        "opts": ["The history of Vietnam's education system.", "The development and benefits of ASEAN cooperation.", "The differences between Southeast Asian countries.", "The challenges facing young people in Vietnam."],
        "ans": 1,
    },
    {"part": "Practice Test 4", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 27. According to paragraph 2, what has Vietnam gained from joining ASEAN?", "opts": ["More opportunities for trade and cultural exchanges.", "Complete solutions to environmental problems.", "Full control over other member countries.", "Fewer opportunities for international cooperation."], "ans": 0},
    {"part": "Practice Test 4", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 28. The word \"These\" in paragraph 2 refers to ______.", "opts": ["foreign investments", "different cultures and traditions", "regional activities", "Vietnamese people"], "ans": 2},
    {"part": "Practice Test 4", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 29. The word \"commitment\" in paragraph 4 is CLOSEST in meaning to ______.", "opts": ["responsibility", "disagreement", "difficulty", "difference"], "ans": 0},
    {"part": "Practice Test 4", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 30. Which of the following is NOT TRUE according to the passage?", "opts": ["ASEAN was established in 1967.", "Vietnam became an ASEAN member in 1995.", "ASEAN exchange programmes help students improve their English skills.", "ASEAN countries have completely solved environmental problems."], "ans": 3},

    # ======================== PRACTICE TEST 5 ========================
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 11. Scientists worry about the ______ of many species of plants and animals from our planet.", "opts": ["eruption", "destruction", "erosion", "disappearance"], "ans": 3},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 12. To climate scientists, personal vehicles are a major ______ of global warming.", "opts": ["cause", "reason", "origin", "result"], "ans": 0},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 13. Environmental pollution is becoming an ______ serious problem that needs to be taken care of as soon as possible.", "opts": ["increasingly", "increasing", "increase", "increased"], "ans": 0},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 14. The building ______ by the architect won an award for its unique design.", "opts": ["designs", "designing", "designed", "is designing"], "ans": 2},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 15. The scientists _______ on this project try to find the solutions to air pollution.", "opts": ["working", "worked", "are working", "who working"], "ans": 0},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 16. Make sure your car runs on unleaded petrol and your home uses sources of _______ energy.", "opts": ["recycling", "reused", "renewable", "recyclable"], "ans": 2},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 17. ____ one hand on the steering wheel, Ann opened a can of soda pop with her free hand.", "opts": ["To keep", "Keep", "In keeping", "Keeping"], "ans": 3},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 18. During the last hundred years we have done great _______ to the environment.", "opts": ["injury", "pollution", "damage", "destruction"], "ans": 2},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 19. Air pollution is a ______ of fossil fuel burning by motor vehicles, factories, aircraft and rockets.", "opts": ["product", "example", "harm", "result"], "ans": 3},
    {"part": "Practice Test 5", "section": "LANGUAGE (2.0 points) – Choose the best answer", "q": "Question 20. _______ entirely in pink, the house became famous among tourists.", "opts": ["To build", "Building", "Built", "Build"], "ans": 2},

    {
        "part": "Practice Test 5",
        "section": "READING – Part 1. Read the passage and choose the best option (21–25)",
        "passage": (
            "El Niño events, the “warm” part of the El Niño Southern Oscillation (ENSO) cycle, start when Pacific trade winds weaken, allowing warm water to move towards the Central Pacific and resulting in changes to weather around the world.\n\n"
            "In combination with climate change, El Niño events make life harder by adding additional **(21) ________** onto wildlife, people, and infrastructure. New research shows that climate change is directly influencing El Niño by strengthening and increasing the frequency of events, in particular, increasing coral bleaching frequency around the Galápagos Islands. The current El Niño event **(22) ________** in June 2026 and is already breaking records, with August breaking the record for the hottest month in recorded history. The National Oceanic and Atmospheric Administration (NOAA) predicts this year’s El Niño to reach “very strong” levels, **(23) ________** can be catastrophic for marine wildlife.\n\n"
            "Although impacts are most strongly felt along the coasts in Eastern Pacific countries like Ecuador and Peru, the impacts are far reaching. Some parts of the world, including the United States, get heavier rains and hurricanes, while others, like India and the Horn of Africa, can experience severe drought. This shift from normal weather trends can lead to agricultural and fishing crises, raise food prices, and harm wildlife and their habitats. **(24) ________** people and wildlife adapt to extreme weather, WWF uses its Oceans Futures platform to identify future climate and fisheries risks and works with coastal communities to protect and **(25) ________** mangrove forests."
        ),
        "q": "Question 21.",
        "opts": ["strain", "effort", "force", "damage"],
        "ans": 0,
    },
    {"part": "Practice Test 5", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 22.", "opts": ["started", "starts", "is starting", "has started"], "ans": 0},
    {"part": "Practice Test 5", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 23.", "opts": ["what", "where", "which", "that"], "ans": 2},
    {"part": "Practice Test 5", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 24.", "opts": ["Help", "Helping", "To help", "To helping"], "ans": 2},
    {"part": "Practice Test 5", "section": "READING – Part 1. Read the passage and choose the best option (21–25)", "q": "Question 25.", "opts": ["reduce", "reform", "restore", "recharge"], "ans": 2},

    {
        "part": "Practice Test 5",
        "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)",
        "passage": (
            "Several cities are dealing with the crisis of overpopulation, causing a **dearth** of resources. Social and economical imbalance among citizens creates problems in a community. As technology grows, the concept of artificial intelligence and internet of things can be used into planning smart cities which can gradually tackle several issues in a coexistent society.\n\n"
            "The building of a smart city requires large investments by the government. Nonetheless, it is one of the best changes possible in lifestyles if done with conscious implementation. Smart cities are designed for optimum usage of space and resources along with an efficient and optimum distribution of benefits. **It** also aims at increasing connectivity at various levels among citizens, as well as between the administration and population. Public properties such as schools, roads, and hospitals are improved. The system can tackle several redundancies of the present system and save time and money. As technology is rapidly advancing, one can acknowledge that one needs to develop their lifestyles accordingly to adapt to present-day demands.\n\n"
            "Smart cities are meant to be environment-friendly. There are devices which can keep track of air purity level, as well as other environmental and health-related factors. The investment in such a city should also include the maintenance of a conscious work-force which shall review and amend the system. Therefore, a smart city shall only reach a wholesome stage if it stands up to the social and psychological needs of the population."
        ),
        "q": "Question 26. Which of the following can be the best title for the passage?",
        "opts": ["The Crisis of Overpopulation", "The Concept and Benefits of Smart cities", "Artificial Intelligence and Human Needs", "Planning and Building Smart Cities"],
        "ans": 1,
    },
    {"part": "Practice Test 5", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 27. The word “dearth” in paragraph 1 is closest in meaning to ______.", "opts": ["scarcity", "surplus", "impoverishment", "abundance"], "ans": 0},
    {"part": "Practice Test 5", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 28. According to paragraph 2, what is the purpose of a smart city?", "opts": ["To create a structured division between administration and the general population to improve management.", "To transform and replace the existing cities with entirely new urban developments for the future.", "To maximise the usage of space and resources and enhance connectivity among citizens.", "To expand government influence and exercise greater control over the activities."], "ans": 2},
    {"part": "Practice Test 5", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 29. The word “It” in paragraph 2 refers to ______.", "opts": ["a smart city", "the population", "a wholesome stage", "the system"], "ans": 0},
    {"part": "Practice Test 5", "section": "READING – Part 2. Read the passage and choose the correct answer (26–30)", "q": "Question 30. According to paragraph 3, which of the following is TRUE about smart cities?", "opts": ["Smart cities can become developed without considering the psychological needs of their residents.", "The development of smart cities requires advanced technology rather than regular reviews of their systems.", "Smart cities can achieve their full potential by focusing mainly on environmental protection.", "Advanced technologies in smart cities can monitor environmental and health-related factors."], "ans": 3},
]

# Phần tự luận viết câu (Questions 31-35 của từng Practice Test trong tracnghiem11.docx)
WRITTEN_11 = [
    # ======================== PRACTICE TEST 1 ========================
    {
        "part": "Practice Test 1",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 31. Jane hasn’t eaten a balanced diet for two months. (was) => The last time ______________________________ two months ago.",
        "answers": ["Jane ate a balanced diet was", "she ate a balanced diet was"],
    },
    {
        "part": "Practice Test 1",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 32. My grandfather started doing regular morning exercise five years ago. (for) => My grandfather ______________________________ five years.",
        "answers": [
            "has done regular morning exercise for",
            "has been doing regular morning exercise for",
            "has done morning exercise for",
        ],
    },
    {
        "part": "Practice Test 1",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 33. This is the first time I have tried such a healthy and balanced diet. (never) => I ______________________________ and balanced diet before.",
        "answers": ["have never tried such a healthy", "'ve never tried such a healthy"],
    },
    {
        "part": "Practice Test 1",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 34. It is three weeks since my mother last had a serious headache. (not) => My mother has ______________________________ three weeks.",
        "answers": ["not had a serious headache for"],
    },
    {
        "part": "Practice Test 1",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 35. Tom has practiced yoga to improve his mental health since last month. (started) => Tom ______________________________ his mental health last month.",
        "answers": [
            "started practicing yoga to improve",
            "started practising yoga to improve",
            "started to practice yoga to improve",
            "started to practise yoga to improve",
        ],
    },

    # ======================== PRACTICE TEST 2 ========================
    {
        "part": "Practice Test 2",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 31. It is unnecessary for you to stay at home and do all the housework. (have) => You ______________________________ at home and do all the housework.",
        "answers": ["don't have to stay", "do not have to stay"],
    },
    {
        "part": "Practice Test 2",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 32. Teenagers should reduce the time they spend on social media. (on) => Teenagers ______________________________ they spend on social media.",
        "answers": ["should cut down on the time"],
    },
    {
        "part": "Practice Test 2",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 33. It is better for Jane to talk to her parents about her problem. (should) => Jane ______________________________ about her problem.",
        "answers": ["should talk to her parents"],
    },
    {
        "part": "Practice Test 2",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 34. Using mobile phones in the classroom is prohibited by our school regulations. (use) => We ______________________________ in the classroom.",
        "answers": ["mustn't use mobile phones", "must not use mobile phones"],
    },
    {
        "part": "Practice Test 2",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 35. It is compulsory for all road users to follow the traffic rules at all times. (must) => All road users ______________________________ at all times.",
        "answers": ["must follow the traffic rules"],
    },

    # ======================== PRACTICE TEST 3 ========================
    {
        "part": "Practice Test 3",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 31. The city authority started building the underground metro system three years ago. (built) => The city authority ______________________________ for three years.",
        "answers": ["has built the underground metro system"],
    },
    {
        "part": "Practice Test 3",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 32. Residents are not allowed to drive petrol-powered cars inside the city's zero-emission zone. (mustn't) => Residents ______________________________ inside the city's zero-emission zone.",
        "answers": ["mustn't drive petrol-powered cars", "mustn't drive petrol powered cars"],
    },
    {
        "part": "Practice Test 3",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 33. How about installing solar panels on the roof of our apartment building to save electricity? (install) => Why don't ______________________________ on the roof of our apartment building to save electricity?",
        "answers": ["we install solar panels"],
    },
    {
        "part": "Practice Test 3",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 34. It is very convenient for commuters to travel around the city by skytrain. (is) => Travelling ______________________________ very convenient for commuters.",
        "answers": ["around the city by skytrain is"],
    },
    {
        "part": "Practice Test 3",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 35. The green tower consumes 50% less energy than normal buildings because it was designed by a famous eco-architect. => Designed ______________________________, the green tower consumes 50% less energy than normal buildings.",
        "answers": ["by a famous eco-architect", "by a famous eco architect"],
    },

    # ======================== PRACTICE TEST 4 ========================
    {
        "part": "Practice Test 4",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 31. Students find it interesting to participate in ASEAN exchange programmes. (in) => Students are interested ______________________________ exchange programmes.",
        "answers": ["in participating in ASEAN"],
    },
    {
        "part": "Practice Test 4",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 32. Truly, Maria can't forget the conference she participated last year. (participating) => Truly, ______________________________ was an unforgettable experience for Maria.",
        "answers": ["participating in the conference last year"],
    },
    {
        "part": "Practice Test 4",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 33. He is worried that he may miss the deadline for applying for the exchange programme. (about) => He is worried ______________________________ for the exchange programme.",
        "answers": ["about missing the deadline for applying", "about missing the deadline"],
    },
    {
        "part": "Practice Test 4",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 34. Nam often volunteers at local community centres at weekends. (is) => Nam’s regular weekend activity ______________________________ local community.",
        "answers": [
            "is volunteering at local community centres",
            "is volunteering at",
            "is doing volunteer work at",
        ],
    },
    {
        "part": "Practice Test 4",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 35. I’m willing to help international students learn about Vietnamese culture. (mind) => I don’t ______________________________ learn about Vietnamese culture.",
        "answers": ["mind helping international students"],
    },

    # ======================== PRACTICE TEST 5 ========================
    {
        "part": "Practice Test 5",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 31. When fossil fuels are burnt for energy, they release CO2 and other greenhouse gases. (burnt) => ______________________________, fossil fuels release CO2 and other greenhouse gases.",
        "answers": ["Burnt for energy", "When burnt for energy"],
    },
    {
        "part": "Practice Test 5",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 32. Many buildings were hit by the heavy storm and got seriously damaged. (hit) => ______________________________, many buildings got seriously damaged.",
        "answers": ["Hit by the heavy storm"],
    },
    {
        "part": "Practice Test 5",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 33. Because Mr. Viet teaches geography, he knows a lot about climate change. (teaching) => ______________________________, Mr. Viet knows a lot about climate change.",
        "answers": ["Teaching geography"],
    },
    {
        "part": "Practice Test 5",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 34. A factory has just opened in the town. It employs 250 people. (employing) => A factory ______________________________ has just opened in the town.",
        "answers": ["employing 250 people"],
    },
    {
        "part": "Practice Test 5",
        "section": "WRITING (1.0 point) – Rewrite using NO MORE THAN SIX words including the word in brackets",
        "prompt": "Question 35. The earthquake devastated the city and left thousands of people homeless. (devastating) => ______________________________, the earthquake left thousands of people homeless.",
        "answers": ["Devastating the city"],
    },
]

# =====================================================================
# 2. NGÂN HÀNG ĐỀ: TRẮC NGHIỆM LISTENING (tracnghiem11-listening.docx)
# =====================================================================
MCQ_LISTENING = [
    # ======================== PRACTICE TEST 1 ========================
    {"part": "Practice Test 1", "section": "Part 1. Getting in shape with the latest trends (True / False)", "audio": "test1_part1.mp3", "q": "Question 1. Many people think it is more expensive to exercise in their homes.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 1", "section": "Part 1. Getting in shape with the latest trends (True / False)", "audio": "test1_part1.mp3", "q": "Question 2. Home gym need is a mat, light weights and some space.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 1", "section": "Part 1. Getting in shape with the latest trends (True / False)", "audio": "test1_part1.mp3", "q": "Question 3. The latest fitness trend is apps on our smart watches, computers …", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 1", "section": "Part 1. Getting in shape with the latest trends (True / False)", "audio": "test1_part1.mp3", "q": "Question 4. These apps don’t provide you with healthy diet advice.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 1", "section": "Part 1. Getting in shape with the latest trends (True / False)", "audio": "test1_part1.mp3", "q": "Question 5. Smart fitness mirrors are like personal trainers providing various exercise programmes.", "opts": ["True", "False"], "ans": 0},

    {"part": "Practice Test 1", "section": "Part 2. A doctor is talking about the flu (Multiple Choice)", "audio": "test1_part2.mp3", "q": "Question 6. People who catch the flu find it hard to _______.", "opts": ["infect others", "breathe normally", "bleed from nose", "sneeze loudly"], "ans": 1},
    {"part": "Practice Test 1", "section": "Part 2. A doctor is talking about the flu (Multiple Choice)", "audio": "test1_part2.mp3", "q": "Question 7. People mostly catch the flu when it’s _______.", "opts": ["summer", "autumn", "winter", "spring"], "ans": 2},
    {"part": "Practice Test 1", "section": "Part 2. A doctor is talking about the flu (Multiple Choice)", "audio": "test1_part2.mp3", "q": "Question 8. The symptoms caused by the flu are _______ than the cold.", "opts": ["more comfortable", "more pleasant", "more noticeable", "more serious"], "ans": 3},
    {"part": "Practice Test 1", "section": "Part 2. A doctor is talking about the flu (Multiple Choice)", "audio": "test1_part2.mp3", "q": "Question 9. The infected person can have symptoms after _______ at the earliest.", "opts": ["one day of virus exposure", "two days at the office", "three days of bad weather", "four days of rest"], "ans": 0},
    {"part": "Practice Test 1", "section": "Part 2. A doctor is talking about the flu (Multiple Choice)", "audio": "test1_part2.mp3", "q": "Question 10. If the flu gets more serious, you should _______.", "opts": ["stay home for a week", "eat healthy food every day", "take medicine regularly", "see a doctor for help"], "ans": 3},

    # ======================== PRACTICE TEST 2 ========================
    {"part": "Practice Test 2", "section": "Part 1. A woman talking about her daughter (True / False)", "audio": "test2_part1.mp3", "q": "Question 1. The woman and her daughter have argued several times recently.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 2", "section": "Part 1. A woman talking about her daughter (True / False)", "audio": "test2_part1.mp3", "q": "Question 2. The woman thinks her daughter should have saved money instead of buying so many new clothes.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 2", "section": "Part 1. A woman talking about her daughter (True / False)", "audio": "test2_part1.mp3", "q": "Question 3. The daughter often plays classical music loudly in her room.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 2", "section": "Part 1. A woman talking about her daughter (True / False)", "audio": "test2_part1.mp3", "q": "Question 4. Last Sunday, the woman shouted at her daughter because she refused to turn off her loud music.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 2", "section": "Part 1. A woman talking about her daughter (True / False)", "audio": "test2_part1.mp3", "q": "Question 5. The biggest problem is the daughter’s request to have privacy.", "opts": ["True", "False"], "ans": 0},

    {"part": "Practice Test 2", "section": "Part 2. Radio interview with Dr. Kinsley (Multiple Choice)", "audio": "test2_part2.mp3", "q": "Question 6. Who is Dr. Kinsley?", "opts": ["A famous singer and TV host", "A famous psychologist", "A teacher and musician", "A news reporter"], "ans": 1},
    {"part": "Practice Test 2", "section": "Part 2. Radio interview with Dr. Kinsley (Multiple Choice)", "audio": "test2_part2.mp3", "q": "Question 7. Which is the most important to teenagers?", "opts": ["fashion", "friendship", "free time", "independence"], "ans": 3},
    {"part": "Practice Test 2", "section": "Part 2. Radio interview with Dr. Kinsley (Multiple Choice)", "audio": "test2_part2.mp3", "q": "Question 8. The author wrote the book because _____.", "opts": ["parents are making many mistakes", "teenagers are only interested in the latest trends", "teenagers spend a lot of time with their friends", "parents argue too much with their teens"], "ans": 0},
    {"part": "Practice Test 2", "section": "Part 2. Radio interview with Dr. Kinsley (Multiple Choice)", "audio": "test2_part2.mp3", "q": "Question 9. What does Dr. Kinsley suggest parents should do?", "opts": ["Stop doing everything for their teenage children", "learn skills and use their time effectively", "Send teenagers to boarding school", "do a part time job to support family"], "ans": 0},
    {"part": "Practice Test 2", "section": "Part 2. Radio interview with Dr. Kinsley (Multiple Choice)", "audio": "test2_part2.mp3", "q": "Question 10. The most important thing teenagers should learn is ______.", "opts": ["to take care of their money", "to make use of their time", "to reduce their stress", "to do their own cooking"], "ans": 2},

    # ======================== PRACTICE TEST 3 ========================
    {"part": "Practice Test 3", "section": "Part 1. Waterside shopping centre (Multiple Choice)", "audio": "test3_part1.mp3", "q": "Question 1. When did the shopping centre open?", "opts": ["three weeks ago", "two months ago", "three years ago", "three days ago"], "ans": 0},
    {"part": "Practice Test 3", "section": "Part 1. Waterside shopping centre (Multiple Choice)", "audio": "test3_part1.mp3", "q": "Question 2. Which mode of transportation does the speaker suggest the best for travelling to Waterside?", "opts": ["coach", "train", "car", "bus"], "ans": 2},
    {"part": "Practice Test 3", "section": "Part 1. Waterside shopping centre (Multiple Choice)", "audio": "test3_part1.mp3", "q": "Question 3. What can you do on the third level?", "opts": ["find a bank", "get information", "buy a pair of shoes", "watch a film"], "ans": 3},
    {"part": "Practice Test 3", "section": "Part 1. Waterside shopping centre (Multiple Choice)", "audio": "test3_part1.mp3", "q": "Question 4. Apart from shopping, what else can you do at Waterside?", "opts": ["go swimming", "go sailing", "feed the ducks", "take a walk"], "ans": 3},
    {"part": "Practice Test 3", "section": "Part 1. Waterside shopping centre (Multiple Choice)", "audio": "test3_part1.mp3", "q": "Question 5. What does the speaker complain about?", "opts": ["there was nowhere to put rubbish", "the food in café was disappointing", "there weren’t any ducks", "the service in the shops was slow"], "ans": 0},

    {"part": "Practice Test 3", "section": "Part 2. Discussion about healthy cities (True / False)", "audio": "test3_part2.mp3", "q": "Question 6. The common view of Mr. Ojo and Ms. Patel about a healthy city is public areas.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 3", "section": "Part 2. Discussion about healthy cities (True / False)", "audio": "test3_part2.mp3", "q": "Question 7. According to Mr. Ojo, people will feel welcome, safe, comfortable when living in a healthy city.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 3", "section": "Part 2. Discussion about healthy cities (True / False)", "audio": "test3_part2.mp3", "q": "Question 8. According to Ms. Patel, a healthy city takes good advantage of water and clean energy and has efficient public transport.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 3", "section": "Part 2. Discussion about healthy cities (True / False)", "audio": "test3_part2.mp3", "q": "Question 9. According to Mr. Mui, public spaces and services available to everybody are qualities of a healthy city.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 3", "section": "Part 2. Discussion about healthy cities (True / False)", "audio": "test3_part2.mp3", "q": "Question 10. According to the moderator, some individuals will take the responsibility for building sustainable city.", "opts": ["True", "False"], "ans": 1},

    # ======================== PRACTICE TEST 4 ========================
    {"part": "Practice Test 4", "section": "Part 1. Conversation between Mr Long and Mai (True / False)", "audio": "test4_part1.mp3", "q": "Question 1. Mai is writing an essay about the different cultures in the ASEAN countries.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 4", "section": "Part 1. Conversation between Mr Long and Mai (True / False)", "audio": "test4_part1.mp3", "q": "Question 2. The ASEAN region has the largest number of people speaking English in the world.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 4", "section": "Part 1. Conversation between Mr Long and Mai (True / False)", "audio": "test4_part1.mp3", "q": "Question 3. About 50 million people speak English in the ASEAN region.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 4", "section": "Part 1. Conversation between Mr Long and Mai (True / False)", "audio": "test4_part1.mp3", "q": "Question 4. The people in the ASEAN region share the same culture.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 4", "section": "Part 1. Conversation between Mr Long and Mai (True / False)", "audio": "test4_part1.mp3", "q": "Question 5. There are over 50 ethnic groups in Viet Nam.", "opts": ["True", "False"], "ans": 0},

    {"part": "Practice Test 4", "section": "Part 2. Passage about ASEAN cooperation (Multiple Choice)", "audio": "test4_part2.mp3", "q": "Question 6. The main aim of ASEAN cooperation is to _______.", "opts": ["create a peaceful and prosperous region.", "develop only the tourism industry.", "improve education in one country.", "organise international competitions."], "ans": 0},
    {"part": "Practice Test 4", "section": "Part 2. Passage about ASEAN cooperation (Multiple Choice)", "audio": "test4_part2.mp3", "q": "Question 7. Which of the following is mentioned as an area of ASEAN cooperation?", "opts": ["Healthcare.", "Education.", "Sports.", "Technology."], "ans": 1},
    {"part": "Practice Test 4", "section": "Part 2. Passage about ASEAN cooperation (Multiple Choice)", "audio": "test4_part2.mp3", "q": "Question 8. What can students do through ASEAN educational activities?", "opts": ["find jobs in foreign countries.", "visit historical sites.", "attend international workshops.", "organise traditional festivals."], "ans": 2},
    {"part": "Practice Test 4", "section": "Part 2. Passage about ASEAN cooperation (Multiple Choice)", "audio": "test4_part2.mp3", "q": "Question 9. What can promoting tourism bring to local people?", "opts": ["More educational programmes.", "More job opportunities.", "Better communication skills.", "More environmental campaigns."], "ans": 1},
    {"part": "Practice Test 4", "section": "Part 2. Passage about ASEAN cooperation (Multiple Choice)", "audio": "test4_part2.mp3", "q": "Question 10. Young people are encouraged to _______ to protect the environment.", "opts": ["travel to different countries.", "study at international universities.", "participate in environmental campaigns.", "organise tourism activities."], "ans": 2},

    # ======================== PRACTICE TEST 5 ========================
    {"part": "Practice Test 5", "section": "Part 1. Preparing a presentation on global warming (True / False)", "audio": "test5_part1.mp3", "q": "Question 1. Group 2 has finished finding all the supporting information for their presentation on global warming.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 5", "section": "Part 1. Preparing a presentation on global warming (True / False)", "audio": "test5_part1.mp3", "q": "Question 2. According to Mai, farming practices like using chemical fertilisers contribute to global warming.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 5", "section": "Part 1. Preparing a presentation on global warming (True / False)", "audio": "test5_part1.mp3", "q": "Question 3. In the past, most industries accepted responsibility for causing global warming.", "opts": ["True", "False"], "ans": 1},
    {"part": "Practice Test 5", "section": "Part 1. Preparing a presentation on global warming (True / False)", "audio": "test5_part1.mp3", "q": "Question 4. Lan mentions that global warming makes it easier for certain infectious diseases to spread.", "opts": ["True", "False"], "ans": 0},
    {"part": "Practice Test 5", "section": "Part 1. Preparing a presentation on global warming (True / False)", "audio": "test5_part1.mp3", "q": "Question 5. Group 2 plans to suggest changing everyday habits as a way to lower carbon footprints.", "opts": ["True", "False"], "ans": 0},

    {"part": "Practice Test 5", "section": "Part 2. Prof. Linn’s talk about global warming (Multiple Choice)", "audio": "test5_part2.mp3", "q": "Question 6. Which of the following is NOT mentioned in the talk?", "opts": ["What global warming is.", "What causes global warming.", "The effects of global warming.", "How to reduce global warming."], "ans": 0},
    {"part": "Practice Test 5", "section": "Part 2. Prof. Linn’s talk about global warming (Multiple Choice)", "audio": "test5_part2.mp3", "q": "Question 7. What is the main purpose of Prof. Linn’s talk?", "opts": ["To make the students understand global warming.", "To make the students understand that it is their duty to reduce global warming.", "To make the students understand what greenhouse gases are.", "To make the students understand that global warming leads to catastrophic weather patterns."], "ans": 1},
    {"part": "Practice Test 5", "section": "Part 2. Prof. Linn’s talk about global warming (Multiple Choice)", "audio": "test5_part2.mp3", "q": "Question 8. How many sources of greenhouse gas emissions does Prof. Linn mention?", "opts": ["one", "two", "three", "four"], "ans": 2},
    {"part": "Practice Test 5", "section": "Part 2. Prof. Linn’s talk about global warming (Multiple Choice)", "audio": "test5_part2.mp3", "q": "Question 9. How many people may have to suffer from the effects of global warming?", "opts": ["A million people.", "Hundreds of people.", "Hundreds of millions of people.", "20–30% of the world’s population."], "ans": 2},
    {"part": "Practice Test 5", "section": "Part 2. Prof. Linn’s talk about global warming (Multiple Choice)", "audio": "test5_part2.mp3", "q": "Question 10. According to the talk, what is the first step to take to help to reduce global warming?", "opts": ["To have a lot of information about the topic.", "To change your lifestyle.", "To inform others about the topic.", "To inspire others to change."], "ans": 0},
]

# =====================================================================
# 3. HÀM HỖ TRỢ CHUẨN HÓA ĐÁP ÁN & LƯU KẾT QUẢ
# =====================================================================
def normalize_answer(value):
    value = unicodedata.normalize("NFKC", value or "").lower().strip()
    value = value.replace("’", "'")
    value = re.sub(r"[.!?;,]+", "", value)
    value = re.sub(r"\s+", " ", value)
    return value


def resolve_audio_path(filename):
    """Tìm file âm thanh theo tên chuẩn hoặc tên gốc E11-PTx-PART y.mp3 ở thư mục gốc hoặc audio/."""
    alias = AUDIO_ALIASES.get(filename)
    names = [filename] + ([alias] if alias else [])
    candidates = []
    for name in names:
        candidates.extend([
            name,
            os.path.join(AUDIO_DIR, name),
        ])
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def save_to_supabase(record):
    """Lưu kết quả lên Supabase nếu đã cấu hình Secrets."""
    if "SUPABASE_URL" not in st.secrets or "SUPABASE_KEY" not in st.secrets:
        return False, "Supabase chưa được cấu hình trong Streamlit Secrets."

    from supabase import create_client

    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    client = create_client(url, key)
    table_name = st.secrets.get("SUPABASE_TABLE", "english11_results")
    client.table(table_name).insert(record).execute()
    return True, "Supabase"


def save_local_csv(record):
    path = "ket_qua_english11.csv"
    new_df = pd.DataFrame([record])
    if os.path.exists(path):
        try:
            old_df = pd.read_csv(path)
            pd.concat([old_df, new_df], ignore_index=True).to_csv(path, index=False, encoding="utf-8-sig")
        except Exception:
            new_df.to_csv(path, index=False, encoding="utf-8-sig")
    else:
        new_df.to_csv(path, index=False, encoding="utf-8-sig")


# =====================================================================
# 4. GIAO DIỆN NGƯỜI DÙNG & KHU VỰC CHỌN BÀI CỦA HỌC SINH
# =====================================================================
st.title("📘 ENGLISH 11 – PRACTICE TESTS & LISTENING")
st.write("Hệ thống luyện đề trực tuyến • Trắc nghiệm 11 & Trắc nghiệm Listening • Chấm điểm tự động")

with st.sidebar:
    st.header("1. Thông tin học sinh")
    student_name = st.text_input("Họ và tên", placeholder="Nhập họ và tên học sinh")
    class_name = st.text_input("Lớp", placeholder="Ví dụ: 11A1")

    st.divider()
    st.header("2. Chọn nội dung làm bài")
    exam_type = st.radio(
        "Chọn dạng bài kiểm tra:",
        [
            "📝 Trắc nghiệm 11 (Language – Reading – Writing)",
            "🎧 Trắc nghiệm Listening (Kỹ năng Nghe)",
        ],
    )

    part_options = [
        "Practice Test 1",
        "Practice Test 2",
        "Practice Test 3",
        "Practice Test 4",
        "Practice Test 5",
        "Tất cả (Full 5 đề)",
    ]
    selected_part = st.selectbox("Chọn đề luyện tập:", part_options)

    st.divider()
    st.caption("Em có thể làm bài nhiều lần. Mỗi lần nộp sẽ được ghi nhận thành một lượt riêng.")

is_listening = exam_type.startswith("🎧")

if is_listening:
    active_mcq = [q for q in MCQ_LISTENING if selected_part == "Tất cả (Full 5 đề)" or q["part"] == selected_part]
    active_written = []
else:
    active_mcq = [q for q in MCQ_11 if selected_part == "Tất cả (Full 5 đề)" or q["part"] == selected_part]
    active_written = [q for q in WRITTEN_11 if selected_part == "Tất cả (Full 5 đề)" or q["part"] == selected_part]

if is_listening:
    st.info(
        f"Bạn đang chọn: **{exam_type}** | Đề: **{selected_part}** — "
        f"Gồm **{len(active_mcq)} câu nghe trắc nghiệm**."
    )
else:
    st.info(
        f"Bạn đang chọn: **{exam_type}** | Đề: **{selected_part}** — "
        f"Gồm **{len(active_mcq)} câu trắc nghiệm (Language & Reading)** và **{len(active_written)} câu viết (Writing)**."
    )

# =====================================================================
# 5. FORM LÀM BÀI
# =====================================================================
form_key = f"form_{'listening' if is_listening else 'mcq11'}_{selected_part}"

with st.form(form_key, clear_on_submit=False):
    st.header("PHẦN A – TRẮC NGHIỆM" if not is_listening else "PHẦN NGHE – LISTENING")
    st.caption("Mỗi câu đúng được 1 điểm. Chưa chọn đáp án thì câu đó được tính 0 điểm.")

    mcq_responses = {}
    current_part = None
    current_section = None
    played_audios = set()

    for i, item in enumerate(active_mcq):
        if item["part"] != current_part:
            current_part = item["part"]
            st.subheader(f"📌 {current_part}")
            current_section = None

        if item["section"] != current_section:
            current_section = item["section"]
            st.markdown(f"**{current_section}**")

        if is_listening and "audio" in item:
            audio_tag = f"{item['part']}_{item['audio']}"
            if audio_tag not in played_audios:
                played_audios.add(audio_tag)
                audio_path = resolve_audio_path(item["audio"])
                if audio_path:
                    st.audio(audio_path)
                else:
                    expected_alias = AUDIO_ALIASES.get(item["audio"])
                    hint = f" hoặc `{expected_alias}`" if expected_alias else ""
                    st.warning(
                        f"🔊 Chưa tìm thấy file âm thanh `{item['audio']}`{hint} "
                        f"ở thư mục gốc hoặc `{AUDIO_DIR}/`."
                    )

        if "passage" in item:
            st.info(item["passage"])

        labels = ["A", "B", "C", "D"]
        choices = [f"{labels[j]}. {opt}" for j, opt in enumerate(item["opts"])]
        mcq_responses[str(i + 1)] = st.radio(
            item["q"],
            choices,
            index=None,
            key=f"mcq_{is_listening}_{selected_part}_{i}",
            label_visibility="visible",
        )

    written_responses = {}
    if active_written:
        st.divider()
        st.header("PHẦN B – VIẾT CÂU (WRITING)")
        st.caption("Viết phần còn thiếu vào ô trống (tối đa 6 từ bao gồm từ gợi ý trong ngoặc). Không cần gõ lại phần đề đã cho sẵn.")
        current_part = None
        current_section = None
        for i, item in enumerate(active_written):
            if item["part"] != current_part:
                current_part = item["part"]
                st.subheader(f"📌 {current_part}")
                current_section = None
            if item["section"] != current_section:
                current_section = item["section"]
                st.markdown(f"**{current_section}**")
            st.markdown(f"**{item['prompt']}**")
            written_responses[str(i + 1)] = st.text_input(
                "Nhập cụm từ điền vào chỗ trống",
                key=f"written_{selected_part}_{i}",
                placeholder="Nhập câu trả lời của em...",
            )

    submitted = st.form_submit_button("NỘP BÀI VÀ CHẤM ĐIỂM", type="primary", use_container_width=True)

# =====================================================================
# 6. CHẤM ĐIỂM & LƯU KẾT QUẢ
# =====================================================================
if submitted:
    if not student_name.strip() or not class_name.strip():
        st.error("Em cần nhập đầy đủ Họ tên và Lớp ở thanh bên trái trước khi nộp bài!")
    else:
        mcq_score = 0
        mcq_review = []
        for i, item in enumerate(active_mcq):
            selected = mcq_responses.get(str(i + 1))
            correct_label = ["A", "B", "C", "D"][item["ans"]]
            correct_text = f"{correct_label}. {item['opts'][item['ans']]}"
            is_correct = selected == correct_text
            mcq_score += int(is_correct)
            mcq_review.append({
                "number": i + 1,
                "part": item["part"],
                "question": item["q"],
                "selected": selected or "Chưa trả lời",
                "correct": correct_text,
                "is_correct": is_correct,
            })

        written_score = 0
        written_review = []
        for i, item in enumerate(active_written):
            response = written_responses.get(str(i + 1), "")
            accepted = {normalize_answer(a) for a in item["answers"]}
            is_correct = normalize_answer(response) in accepted
            written_score += int(is_correct)
            written_review.append({
                "number": i + 1,
                "part": item["part"],
                "prompt": item["prompt"],
                "response": response,
                "accepted": item["answers"][0],
                "is_correct": is_correct,
            })

        total_correct = mcq_score + written_score
        total_questions = len(active_mcq) + len(active_written)
        percent = round(total_correct / total_questions * 100, 2) if total_questions else 0.0
        attempt_id = str(uuid.uuid4())[:8].upper()
        now = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d %H:%M:%S")
        mode_short = "Listening 11" if is_listening else "Trắc nghiệm 11"
        review_flags = f"Dạng bài: {mode_short} | Phạm vi: {selected_part}"

        record = {
            "timestamp_vietnam": now,
            "attempt_id": attempt_id,
            "student_name": student_name.strip(),
            "class_name": class_name.strip(),
            "mcq_correct": mcq_score,
            "mcq_total": len(active_mcq),
            "written_correct": written_score,
            "written_total": len(active_written),
            "total_correct": total_correct,
            "total_questions": total_questions,
            "percent": percent,
            "mcq_answers_json": json.dumps(mcq_responses, ensure_ascii=False),
            "written_answers_json": json.dumps(written_responses, ensure_ascii=False),
            "review_flags": review_flags,
        }
        st.session_state["last_result"] = {
            "record": record,
            "mcq_review": mcq_review,
            "written_review": written_review,
            "is_listening": is_listening,
        }

        saved_to_database = False
        database_message = ""
        try:
            saved_to_database, database_message = save_to_supabase(record)
        except Exception as exc:
            database_message = f"Không thể ghi vào Supabase: {exc}"

        if saved_to_database:
            st.session_state["save_status"] = ("success", "Đã lưu lượt làm vào cơ sở dữ liệu trực tuyến.")
        else:
            try:
                save_local_csv(record)
                st.session_state["save_status"] = (
                    "warning",
                    f"{database_message} Đã lưu dự phòng vào tệp `ket_qua_english11.csv`.",
                )
            except Exception as exc:
                st.session_state["save_status"] = (
                    "error",
                    f"{database_message} Đồng thời không lưu được CSV dự phòng: {exc}",
                )

# =====================================================================
# 7. HIỂN THỊ KẾT QUẢ & ĐÁP ÁN CHI TIẾT
# =====================================================================
if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    record = result["record"]
    st.divider()
    st.header("📊 KẾT QUẢ BÀI LÀM")

    if result["is_listening"]:
        c1, c2 = st.columns(2)
        c1.metric("Listening (Trắc nghiệm)", f"{record['mcq_correct']}/{record['mcq_total']}")
        c2.metric("Tỷ lệ đúng", f"{record['percent']}%")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Trắc nghiệm (Language & Reading)", f"{record['mcq_correct']}/{record['mcq_total']}")
        c2.metric("Viết câu (Writing)", f"{record['written_correct']}/{record['written_total']}")
        c3.metric("Tổng điểm", f"{record['total_correct']}/{record['total_questions']}", f"{record['percent']}%")

    st.write(f"**Học sinh:** {record['student_name']}  ·  **Lớp:** {record['class_name']}")
    st.write(f"**Mã lượt làm:** {record['attempt_id']}  ·  **Thời gian:** {record['timestamp_vietnam']}  ·  **{record['review_flags']}**")

    status_kind, status_text = st.session_state.get("save_status", ("warning", "Chưa xác định trạng thái lưu."))
    if status_kind == "success":
        st.success(status_text)
    elif status_kind == "error":
        st.error(status_text)
    else:
        st.warning(status_text)

    with st.expander("Xem chi tiết đáp án Trắc nghiệm"):
        for item in result["mcq_review"]:
            symbol = "✅" if item["is_correct"] else "❌"
            st.markdown(f"{symbol} **[{item['part']}]** {item['question']}")
            st.write(f"Em chọn: {item['selected']}  |  Đáp án đúng: **{item['correct']}**")

    if result["written_review"]:
        with st.expander("Xem chi tiết đáp án Phần Viết (Writing)"):
            for item in result["written_review"]:
                symbol = "✅" if item["is_correct"] else "❌"
                st.markdown(f"{symbol} **[{item['part']}]** {item['prompt']}")
                st.write(f"Em trả lời: {item['response'] or 'Chưa trả lời'}")
                if not item["is_correct"]:
                    st.write(f"Đáp án tham khảo: **{item['accepted']}**")

with st.expander("Hướng dẫn dành cho giáo viên: Cấu hình Audio & Supabase"):
    st.markdown("""
1. **File âm thanh Listening:** Ứng dụng tự động nhận diện các file `.mp3` đặt ở thư mục gốc hoặc thư mục `audio/` theo tên gốc (`E11-PT1-PART 1.mp3`, ...) hoặc tên chuẩn (`test1_part1.mp3`, ...).
2. **Lưu điểm lên Supabase:** Nhập `SUPABASE_URL`, `SUPABASE_KEY` (và tùy chọn `SUPABASE_TABLE = "english11_results"`) vào **Streamlit Community Cloud → App settings → Secrets**.
""")
