USE [DW_BIBLIOTECA]
GO
/****** Object:  Table [dbo].[dim_carrera]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[dim_carrera](
	[id_carrera] [int] NOT NULL,
	[nombre_carrera] [varchar](100) NULL,
	[id_facultad] [int] NULL,
PRIMARY KEY CLUSTERED 
(
	[id_carrera] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[dim_categoria]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[dim_categoria](
	[id_categoria] [int] NOT NULL,
	[nombre_categoria] [varchar](100) NULL,
PRIMARY KEY CLUSTERED 
(
	[id_categoria] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[dim_estudiante]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[dim_estudiante](
	[id_estudiante] [int] NOT NULL,
	[nombre_estudiante] [varchar](100) NULL,
	[ciclo] [int] NULL,
	[id_carrera] [int] NULL,
PRIMARY KEY CLUSTERED 
(
	[id_estudiante] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[dim_facultad]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[dim_facultad](
	[id_facultad] [int] NOT NULL,
	[nombre_facultad] [varchar](100) NULL,
	[decano] [varchar](100) NULL,
PRIMARY KEY CLUSTERED 
(
	[id_facultad] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[dim_libro]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[dim_libro](
	[id_libro] [int] NOT NULL,
	[titulo] [varchar](200) NULL,
	[autor] [varchar](100) NULL,
	[id_categoria] [int] NULL,
PRIMARY KEY CLUSTERED 
(
	[id_libro] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[dim_recurso]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[dim_recurso](
	[id_recurso] [int] NOT NULL,
	[tipo_recurso] [varchar](50) NULL,
	[total_disponibles] [int] NULL,
	[estado] [varchar](50) NULL,
PRIMARY KEY CLUSTERED 
(
	[id_recurso] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[dim_tiempo]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[dim_tiempo](
	[id_tiempo] [int] NOT NULL,
	[fecha] [date] NULL,
	[anio] [int] NULL,
	[mes] [int] NULL,
PRIMARY KEY CLUSTERED 
(
	[id_tiempo] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[fact_biblioteca]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[fact_biblioteca](
	[id_fact] [int] NOT NULL,
	[id_estudiante] [int] NULL,
	[id_libro] [int] NULL,
	[id_tiempo] [int] NULL,
	[solicitudes] [int] NULL,
	[satisfaccion] [float] NULL,
	[estado] [varchar](50) NULL,
	[id_recurso] [int] NULL,
PRIMARY KEY CLUSTERED 
(
	[id_fact] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[FactKPIs]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[FactKPIs](
	[KPIKey] [int] IDENTITY(1,1) NOT NULL,
	[NombreKPI] [varchar](150) NULL,
	[TipoAnalitica] [varchar](50) NULL,
	[Valor] [varchar](50) NULL,
	[Meta] [decimal](10, 2) NULL,
	[Unidad] [varchar](50) NULL,
	[FechaCalculo] [datetime] NULL,
PRIMARY KEY CLUSTERED 
(
	[KPIKey] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
/****** Object:  Table [dbo].[FactPredicciones]    Script Date: 26/05/2026 17:45:49 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[FactPredicciones](
	[PrediccionKey] [int] IDENTITY(1,1) NOT NULL,
	[id_tiempo] [int] NULL,
	[VariablePredictiva] [varchar](100) NULL,
	[ValorPredicho] [decimal](10, 2) NULL,
	[TipoMetrica] [varchar](100) NULL,
	[ExactitudValor] [varchar](50) NULL,
	[PrecisionValor] [varchar](50) NULL,
PRIMARY KEY CLUSTERED 
(
	[PrediccionKey] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
ALTER TABLE [dbo].[dim_carrera]  WITH CHECK ADD FOREIGN KEY([id_facultad])
REFERENCES [dbo].[dim_facultad] ([id_facultad])
GO
ALTER TABLE [dbo].[dim_estudiante]  WITH CHECK ADD FOREIGN KEY([id_carrera])
REFERENCES [dbo].[dim_carrera] ([id_carrera])
GO
ALTER TABLE [dbo].[dim_libro]  WITH CHECK ADD FOREIGN KEY([id_categoria])
REFERENCES [dbo].[dim_categoria] ([id_categoria])
GO
ALTER TABLE [dbo].[fact_biblioteca]  WITH CHECK ADD FOREIGN KEY([id_estudiante])
REFERENCES [dbo].[dim_estudiante] ([id_estudiante])
GO
ALTER TABLE [dbo].[fact_biblioteca]  WITH CHECK ADD FOREIGN KEY([id_libro])
REFERENCES [dbo].[dim_libro] ([id_libro])
GO
ALTER TABLE [dbo].[fact_biblioteca]  WITH CHECK ADD FOREIGN KEY([id_tiempo])
REFERENCES [dbo].[dim_tiempo] ([id_tiempo])
GO
ALTER TABLE [dbo].[fact_biblioteca]  WITH CHECK ADD  CONSTRAINT [fk_fact_biblioteca_recurso] FOREIGN KEY([id_recurso])
REFERENCES [dbo].[dim_recurso] ([id_recurso])
GO
ALTER TABLE [dbo].[fact_biblioteca] CHECK CONSTRAINT [fk_fact_biblioteca_recurso]
GO
