# 단행본·언론보도 번역, 공저자 로마자 표기, 학술지 영문명 (build_tr_items.py 가 사용)
BOOKS = {  # id: (title en/ja/zh, publisher en/ja/zh)
 "b001": (("Media Artificial Intelligence: Focusing on Deep Learning Applications in Video (Foundation for Broadcast Culture Series 238)","メディア人工知能:映像分野でのディープラーニング活用を中心に(放送文化振興叢書238)","媒体人工智能:以视频领域深度学习应用为中心(广播文化振兴丛书238)"),("Seoul: Yulgok Publishing","ソウル:栗谷出版社","首尔:栗谷出版社")),
 "b002": (("Blockchain-Based Business Models for Newspapers","ブロックチェーンベースの新聞社ビジネスモデル","基于区块链的报社商业模式"),None),
 "b003": (("Media Innovation and News Storytelling","メディア革新とニュースストーリーテリング","媒体创新与新闻叙事"),("Seoul: Korea National Open University Press","ソウル:韓國放送通信大學校出版文化院","首尔:韓國放送通信大學校出版文化院")),
 "b004": (("Media Blockchain: The Technology of Platformlessness","メディア・ブロックチェーン、プラットフォームレスの技術","媒体区块链:无平台化的技术"),None),
 "b005": (("News Media Startup Accelerators","ニュースメディア・スタートアップ・アクセラレーター","新闻媒体创业加速器"),None),
 "b006": (("News Media Startups: Ecosystem and Business Models","ニュースメディア・スタートアップ:エコシステムとビジネスモデル","新闻媒体创业公司:生态与商业模式"),None),
 "b007": (("Strategies for Revitalizing Media Culture Technology","メディア文化技術の活性化方策","媒体文化技术活跃化方案"),None),
 "b008": (("A Study of User-Participatory News Big Data Services","利用者参加型ニュースビッグデータサービス研究","用户参与型新闻大数据服务研究"),None),
 "b009": (("A Study of News Big Data Analysis Systems","ニュースビッグデータ分析システム研究","新闻大数据分析系统研究"),None),
 "b010": (("Innovation Strategies for the Smart Media News Ecosystem","スマートメディア・ニュースエコシステムの革新戦略","智能媒体新闻生态创新战略"),None),
 "r001": (("Innovation Challenges for Journalism in the AX Era","AX時代のジャーナリズムの革新課題","AX时代新闻业的创新课题"),None),
 "r002": (("A Statistical Survey of Science Coverage in Korean Media (2024–2025)","2024-25年 国内科学報道の現況統計調査","2024—25年国内科学新闻报道现状统计调查"),("Seoul: Korea Foundation for Science and Creativity","ソウル:韓国科学創意財団","首尔:韩国科学创意财团")),
 "r003": (("How Should Yonhap News Articles Change in the AI Era?","AI時代に連合ニュースの記事はどう変わるべきか","人工智能时代联合通讯社的报道应如何改变"),("Seoul: Korea News Agency Commission","ソウル:ニュース通信振興会","首尔:新闻通信振兴会")),
}
KPF = ("Seoul: Korea Press Foundation","ソウル:韓國言論振興財團","首尔:韓國言論振興財團")
MEDIA = [  # (date, press) : (title en/ja/zh), (press en/ja/zh)
 (("2025.10.24","연합뉴스"),("Gangwon Journalists Association, Korean Society for Journalism and Communication Studies, and Press Arbitration Commission Hold AI Utilization Strategy Seminar","江原記者協会・한국언론학회・言論仲裁委員会、AI活用戦略セミナー","江原记者协会、한국언론학회、新闻仲裁委员会举办AI应用战略研讨会"),("Yonhap News Agency","聯合ニュース","联合通讯社")),
 (("2025.8.27","스포츠동아"),("Korean Society for Media Policy Studies Holds Academic Seminar on 'Coexistence of AI and Journalism'","한국미디어정책학회、『AIとジャーナリズムの共存』学術セミナー","한국미디어정책학회举办“人工智能与新闻业共存”学术研讨会"),("Sports Donga","スポーツ東亜","体育东亚")),
 (("2025.4.30","반론보도닷컴"),("Similar Articles across Media: Healthy Journalism Depends on the Diversity of Sources","メディアごとに似た記事…健全なジャーナリズムは取材源の多様性にかかっている","各家媒体报道雷同……健康的新闻业取决于信息来源的多样性"),("Banron Bodo (Rebuttal Report)","反論報道ドットコム","反论报道网")),
 (("2025.1.17","내일신문"),("Democratic Party Mounts 'Public Opinion Campaign' Ahead of Veto on 'AI Textbooks'","『AI教科書』拒否権を前に民主党が『世論戦』","“AI教科书”否决权在即,民主党展开“舆论战”"),("Naeil Shinmun","内日新聞","内日新闻")),
 (("2024.9.24","중도일보"),("Forum Opens to Explore Generative AI Use and Innovation in Newsrooms","生成AI技術のニュースルーム活用と革新を探る場が開かれる","探讨生成式AI技术在新闻编辑室应用与创新的论坛举行"),("Joongdo Ilbo","中道日報","中道日报")),
 (("2024.7.18","아주경제"),("'What Is the Role of Science Journalism in the AI Era?'... Science Journalists Conference Opens Today","「AI時代の科学報道の役割は」…本日科学記者大会開催","“人工智能时代科学新闻的作用是什么”……科学记者大会今日举行"),("Ajunews","亜洲経済","亚洲经济")),
 (("2024.6.18","경향신문"),("Controversy over Lee Jae-myung's 'Inappropriate View of the Press' Spreads... 'Encourages Partisan Journalism'","李在明氏の「不適切な言論観」論争拡大…「党派的ジャーナリズムを助長」","李在明“不当媒体观”争议扩大……“助长党派性新闻”"),("The Kyunghyang Shinmun","京郷新聞","京乡新闻")),
 (("2024.5.30","한국경제"),("[Book Village] If AI Is Applied to Media... 'Media Artificial Intelligence,' a Book Combining Theory and Practice","[本の村]AIをメディアに適用するなら…理論と実務を兼ね備えた本『メディア人工知能』","[图书村]如果把AI应用于媒体……兼具理论与实务的《媒体人工智能》"),("The Korea Economic Daily","韓国経済新聞","韩国经济新闻")),
 (("2024.3.6","미디어펜"),("Korean Society for Journalism and Communication Studies Symposium on 'Corporate ESG and the Mutually Beneficial Role of the Press and Media'","한국언론학회「企業ESGとメディアの共生的役割」シンポジウム","한국언론학회“企业ESG与媒体的共生作用”研讨会"),("MediaPen","メディアペン","MediaPen")),
 (("2023.12.11","충청뉴스"),("Professors Park Han-na and Park Dae-min of Sun Moon University Win Paper of the Year from the Korean Society for Advertising and PR Practices","鮮文大学校の朴ハンナ・朴大旻教授、広告PR実学会『今年の論文賞』","鲜文大学朴汉娜、朴大旻教授荣获广告PR实学会“年度论文奖”"),("Chungcheong News","忠清ニュース","忠清新闻")),
 (("2023.11.14","한국기자협회"),("'AI Companies Should Consider the News Ecosystem and Cooperate with the Press on Technology'","「AI企業は報道・ニュースエコシステムを考慮し技術協力を」","“人工智能企业应关注媒体与新闻生态并开展技术合作”"),("Journalists Association of Korea","韓国記者協会","韩国记者协会")),
 (("2022.7.12","매경이코노미"),("A Strong NFT Country Is a Cultural Powerhouse: 'Beyond Artworks to a New Financial Industry'","NFT強国が文化強国…「芸術品を超えて新金融産業へ」","NFT强国即文化强国……“超越艺术品,迈向新金融产业”"),("Maekyung Economy","毎経エコノミー","每经经济")),
 (("2022.06.01","미디어오늘"),("Crypto for Reading Articles? News Organizations Introduce 'Reader Reward Systems'","記事を読めばコイン?「読者報酬システム」を導入する報道機関","读文章就能赚币?推出“读者奖励系统”的媒体机构"),("Media Today","メディア・トゥデイ","Media Today")),
 (("2021.11.22","헬스인뉴스"),("Korea Health Communication Association Second-Half Conference Concludes Korea Press Foundation Session on 'Quality Evaluation of Infectious Disease Reporting'","한국헬스커뮤니케이션학회 後期学術大会「感染症報道の品質評価」言論振興財団セッション盛況","한국헬스커뮤니케이션학회下半年学术大会“传染病报道质量评估”言论振兴财团专场圆满结束"),("Health in News","ヘルス・イン・ニュース","Health in News")),
 (("2021.8.9","IPN뉴스"),("Sejong Center for Creative Economy and Innovation Joins Sun Moon University to Foster Local Creators","世宗創造経済革新センター、鮮文大学校と提携しローカルクリエイター育成へ","世宗创造经济革新中心携手鲜文大学培育本地创作者"),("IPN News","IPNニュース","IPN新闻")),
 (("2020.6","MBN"),("'The News Footage You Are Watching Now Is Building Artificial Intelligence'","「いまご覧のニュース映像が人工知能を作ります」","“您现在观看的新闻视频正在造就人工智能”"),("MBN","MBN","MBN")),
 (("2020.6.4","매일경제신문"),("KDX, Korea's Leading Data Exchange... Video Data Gives Wings to 'AI Hub'","韓国代表データ取引所KDX…動画データで『AIハブ』に翼","韩国代表性数据交易所KDX……视频数据为“AI Hub”插上翅膀"),("Maeil Business Newspaper","毎日経済新聞","每日经济新闻")),
]
# 공저자 로마자 표기 (성, 이름 첫 글자)
NAMES = {
"박대민":"Park, D.","강남용":"Kang, N.-Y.","강지안":"Kang, J.-A.","공훈의":"Kong, H.-U.","곽은아":"Kwak, E.-A.","김규찬":"Kim, K.-C.","김기남":"Kim, K.-N.","김상현":"Kim, S.-H.","김선호":"Kim, S.-H.","김수정":"Kim, S.-J.","김예지":"Kim, Y.-J.","김옥태":"Kim, O.-T.","김창욱":"Kim, C.-W.","나건웅":"Na, K.-U.","명승은":"Myung, S.-E.","문상진":"Moon, S.-J.","민경영":"Min, K.-Y.","박동혁":"Park, D.-H.","박상현":"Park, S.-H.","박서연":"Park, S.-Y.","박소영":"Park, S.-Y.","박소정":"Park, S.-J.","박수호":"Park, S.-H.","박영서":"Park, Y.-S.","박용하":"Park, Y.-H.","박정일":"Park, J.-I.","박준규":"Park, J.-K.","박진우":"Park, J.-W.","박한나":"Park, H.-N.","반진욱":"Ban, J.-W.","배준희":"Bae, J.-H.","백영민":"Bai, Y.-M.","변기영":"Byun, K.-Y.","서봉원":"Suh, B.-W.","서희정":"Seo, H.-J.","손재권":"Son, J.-K.","송정우":"Song, J.-W.","양정애":"Yang, J.-A.","오다슬":"Oh, D.-S.","오세욱":"Oh, S.-W.","오창학":"Oh, C.-H.","온병원":"On, B.-W.","유경한":"Yoo, K.-H.","유용민":"Yoo, Y.-M.","유재연":"Yoo, J.-Y.","유지선":"Yoo, J.-S.","윤원미":"Yoon, W.-M.","윤은별":"Yoon, E.-B.","이규탁":"Lee, K.-T.","이동인":"Lee, D.-I.","이보라":"Lee, B.-R.","이상규":"Lee, S.-K.","이상은":"Lee, S.-E.","이성민":"Lee, S.-M.","이소은":"Lee, S.-E.","이재원":"Lee, J.-W.","이준희":"Lee, J.-H.","이중식":"Lee, J.-S.","이한종":"Lee, H.-J.","이혜림":"Lee, H.-R.","임소영":"Ihm, S.-Y.","임정욱":"Lim, J.-W.","정대수":"Jung, D.-S.","정민화":"Jung, M.-H.","정세훈":"Jeong, S.-H.","정용국":"Jung, Y.-K.","정재호":"Jung, J.-H.","정정욱":"Jung, J.-W.","조현미":"Cho, H.-M.","최서인":"Choi, S.-I.","최순욱":"Choi, S.-W.","최승영":"Choi, S.-Y.","최종찬":"Choi, J.-C.","최민재":"Choi, M.-J.","하수지":"Ha, S.-J.","하효지":"Ha, H.-J.","현옥란":"Hyun, O.-R.","홍석경":"Hong, S.-K.",
}
JOURNALS = {
"한국언론학보":"Korean Journal of Journalism & Communication Studies","한국언론정보학보":"Korean Journal of Communication & Information","사이버커뮤니케이션학보":"Journal of Cybercommunication Academic Society","커뮤니케이션 이론":"Communication Theories","커뮤니케이션이론":"Communication Theories","광고PR실학연구":"Journal of Practical Research in Advertising and Public Relations","정보과학회 논문지":"Journal of KIISE","한국HCI학회 논문지":"Journal of the HCI Society of Korea","언론과사회":"Media & Society","언론정보연구":"Journal of Communication Research","방송과커뮤니케이션":"Broadcasting and Communication","방송문화연구":"Broadcasting Culture Research","도서관":"Library (Dosogwan)","정보통신정책연구":"Information and Telecommunications Policy Research","정보화정책":"Informatization Policy","중국지식네트워크":"Chinese Knowledge Network","중소연구":"Korea Small Business Review","통합인문학연구":"Integrated Humanities Studies","현대중국연구":"Journal of Modern China Studies",
}
