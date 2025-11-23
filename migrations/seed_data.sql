INSERT INTO teams (team_name) VALUES 
('backend'),
('frontend'),
('mobile'),
('devops'),
('qa');

INSERT INTO users (user_id, username, is_active, team_id) VALUES 
('user_1', 'Алексей Иванов', true, 1),
('user_2', 'Мария Петрова', true, 1),
('user_3', 'Сергей Сидоров', true, 1),
('user_4', 'Елена Козлова', false, 1), 
('user_5', 'Дмитрий Новиков', true, 1),
('user_6', 'Ольга Морозова', true, 1),

('user_7', 'Анна Смирнова', true, 2),
('user_8', 'Иван Кузнецов', true, 2),
('user_9', 'Татьяна Попова', true, 2),
('user_10', 'Павел Васильев', true, 2),
('user_11', 'Юлия Павлова', false, 2), 
('user_12', 'Михаил Семенов', true, 2),

('user_13', 'Наталья Федорова', true, 3),
('user_14', 'Андрей Михайлов', true, 3),
('user_15', 'Екатерина Алексеева', true, 3),
('user_16', 'Артем Орлов', true, 3),
('user_17', 'Светлана Лебедева', true, 3),
('user_18', 'Владимир Егоров', false, 3), 

('user_19', 'Олег Ковалев', true, 4),
('user_20', 'Ирина Зайцева', true, 4),
('user_21', 'Константин Соловьев', true, 4),
('user_22', 'Людмила Виноградова', true, 4),
('user_23', 'Роман Богданов', false, 4), 
('user_24', 'Алина Крылова', true, 4),

('user_25', 'Георгий Герасимов', true, 5),
('user_26', 'Валерия Тихонова', true, 5),
('user_27', 'Станислав Медведев', true, 5),
('user_28', 'Ангелина Савельева', true, 5),
('user_29', 'Виктор Романов', false, 5), 
('user_30', 'Кристина Жукова', true, 5);

INSERT INTO pull_requests (pull_request_id, title, author_id, status, created_at) VALUES 
('PR-001', 'Рефакторинг аутентификации', 1, 'OPEN', NOW() - INTERVAL '5 days'),
('PR-002', 'Добавление кэширования API', 2, 'MERGED', NOW() - INTERVAL '3 days'),
('PR-003', 'Исправление бага в UI', 7, 'OPEN', NOW() - INTERVAL '1 day'),
('PR-004', 'Обновление зависимостей', 13, 'MERGED', NOW() - INTERVAL '2 days'),
('PR-005', 'Оптимизация запросов к БД', 5, 'OPEN', NOW() - INTERVAL '6 hours'),
('PR-006', 'Добавление новых тестов', 25, 'OPEN', NOW() - INTERVAL '3 hours'),
('PR-007', 'Интеграция с внешним API', 19, 'MERGED', NOW() - INTERVAL '4 days'),
('PR-008', 'Реализация dark theme', 8, 'OPEN', NOW() - INTERVAL '12 hours');