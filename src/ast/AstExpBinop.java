package ast;

import types.*;

public class AstExpBinop extends AstExp
{
	int op;
	public AstExp left;
	public AstExp right;

	public static final int OP_PLUS = 0;
	public static final int OP_MINUS = 1;
	public static final int OP_TIMES = 2;
	public static final int OP_DIV = 3;
	public static final int OP_EQ = 6;

	/*****************************************************/
	/* Fold +, -, *, / over constant int operands so that */
	/* e.g. new int[1-1] and x/(2-2) are caught as well. */
	/*****************************************************/
	@Override
	public Integer constValue()
	{
		Integer l = left.constValue();
		Integer r = right.constValue();
		if (l == null || r == null)
		{
			return null;
		}
		switch (op)
		{
			case OP_PLUS:  return l + r;
			case OP_MINUS: return l - r;
			case OP_TIMES: return l * r;
			case OP_DIV:   return (r == 0) ? null : l / r;
			default:       return null;
		}
	}

	/******************/
	/* CONSTRUCTOR(S) */
	/******************/
	public AstExpBinop(AstExp left, AstExp right, int op)
	{
		/******************************/
		/* SET A UNIQUE SERIAL NUMBER */
		/******************************/
		serialNumber = AstNodeSerialNumber.getFresh();

		/***************************************/
		/* PRINT CORRESPONDING DERIVATION RULE */
		/***************************************/
		System.out.print("====================== exp -> exp BINOP exp\n");

		/*******************************/
		/* COPY INPUT DATA MENBERS ... */
		/*******************************/
		this.left = left;
		this.right = right;
		this.op = op;
	}
	
	/*************************************************/
	/* The printing message for a binop exp AST node */
	/*************************************************/
	public void printMe()
	{
		String sop="";
		
		/*********************************/
		/* CONVERT OP to a printable sop */
		/*********************************/
		if (op == 0) {sop = "+";}
		if (op == 1) {sop = "-";}
		if (op == 3) {sop = "=";}

		/**********************************/
		/* AST NODE TYPE = AST BINOP EXP */
		/*********************************/
		System.out.print("AST NODE BINOP EXP\n");
		System.out.format("BINOP EXP(%s)\n",sop);

		/**************************************/
		/* RECURSIVELY PRINT left + right ... */
		/**************************************/
		if (left != null) left.printMe();
		if (right != null) right.printMe();

		/***************************************/
		/* PRINT Node to AST GRAPHVIZ DOT file */
		/***************************************/
		AstGraphviz.getInstance().logNode(
                serialNumber,
			String.format("BINOP(%s)",sop));
		
		/****************************************/
		/* PRINT Edges to AST GRAPHVIZ DOT file */
		/****************************************/
		if (left  != null) AstGraphviz.getInstance().logEdge(serialNumber,left.serialNumber);
		if (right != null) AstGraphviz.getInstance().logEdge(serialNumber,right.serialNumber);
	}

	public Type semantMe()
	{
		if (left  == null || right == null)
		{
			throwError();
		}
		
		Type leftType = left.semantMe();
		Type rightType = right.semantMe();

		if (op == OP_PLUS)
		{
			if ((leftType == TypeInt.getInstance()) && (rightType == TypeInt.getInstance()))
			{
				return TypeInt.getInstance();
			}

			if ((leftType == TypeString.getInstance()) && (rightType == TypeString.getInstance()))
			{
				return TypeString.getInstance();
			}
			throwError();
		}

		if (op == OP_EQ)
		{
			if (!Type.canCompareEq(leftType, rightType))
			{
				throwError();
			}
			return TypeInt.getInstance();
		}

		if (op == OP_DIV)
		{
			if (leftType != TypeInt.getInstance() || rightType != TypeInt.getInstance())
			{
				throwError();
			}
			Integer divisor = right.constValue();
			if (divisor != null && divisor == 0)
			{
				throwError();
			}
			return TypeInt.getInstance();
		}
		
		if (leftType == TypeInt.getInstance() && rightType == TypeInt.getInstance())
		{
			return TypeInt.getInstance();
		}

		throwError();
		return null;
	}
}
